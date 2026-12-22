#!/usr/bin/env python3
"""Open water in a basin from the snow-free scenes of a Sentinel-2 stack: how often each cell is water, patches over 5,000 m2 with their centre and height, and a map over a late-summer true-ish colour: water_map.py <domain> <out.png>."""
import sys
import geopandas as gpd, numpy as np, pandas as pd, rasterio
from rasterio.features import rasterize; from rasterio.transform import from_origin; from rasterio.warp import reproject, Resampling; from scipy import ndimage
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
dom, out = sys.argv[1:3]; nm = dom.split("_")[0]; R = f"data/domain_{dom}/"; S = np.load(R + "observations/imagery/s2_stack.npz"); X, D, E = S["x"], pd.to_datetime(S["date"]), int(S["epsg"]); c = int(S["cell"]) if "cell" in S else 20; T = from_origin(*S["origin"], c, c); sh = X.shape[2:]
m = D.month.isin([7, 8, 9]); X = X[m].astype("float32"); G, N, W, C = X[:, 0], X[:, 2], X[:, 3], X[:, 4]; ok = (G > 1) & ~np.isin(C, (0, 1, 3, 8, 9, 10)); w = ((G - N) / np.maximum(G + N, 1) > .2) & ((G - W) / np.maximum(G + W, 1) > .5) & (W < 500) & (N < 1500) & (G > 250) & (G < 2500)
f = (w & ok).sum(0) / np.maximum(ok.sum(0), 1); h = gpd.read_file(R + f"shapefiles/catchment/{nm}_HRUs_elevation.shp").to_crs(E); b = rasterize(zip(h.geometry, h.GRU_ID.astype(int)), sh, transform=T, fill=0); z = np.zeros(sh)
import glob; e = [q for q in glob.glob(R + "attributes/elevation/dem/*_elv.tif") if "bed" not in q and "glacier" not in q][0]
with rasterio.open(e) as r: reproject(r.read(1).astype(float), z, src_transform=r.transform, src_crs=r.crs, dst_transform=T, dst_crs=f"EPSG:{E}", resampling=Resampling.bilinear)
l, k = ndimage.label((f > .4) & (b > 0), np.ones((3, 3))); a = ndimage.sum(np.ones(sh), l, range(1, k + 1)) * c * c; o = []
for i in np.where(a >= 5000)[0]: r_, c_ = np.where(l == i + 1); x, y = T * (c_.mean() + .5, r_.mean() + .5); o.append((round(x), round(y), a[i], b[r_[0], c_[0]], z[r_, c_].mean(), f[r_, c_].mean()))
o = pd.DataFrame(o, columns=["x", "y", "m2", "GRU", "height", "wet share"]).sort_values("m2", ascending=False); print(o.round(2).to_string(index=False)); print("all patches km2", a.sum() / 1e6, "over 5000 m2", o.m2.sum() / 1e6)
A = [i for i in range(len(X)) if D[m][i].month in (8, 9) and ok[i].mean() > .97]; q = np.median(X[A][:, [3, 2, 0]], 0) if A else X[0][[3, 2, 0]]; ext = (T.c, T.c + c * sh[1], T.f - c * sh[0], T.f)
g, ax = plt.subplots(figsize=(9, 9 * sh[0] / sh[1])); ax.imshow(np.clip(np.moveaxis(q, 0, 2) / 4500, 0, 1) ** .7, extent=ext); ax.contour(np.linspace(ext[0], ext[1], sh[1]), np.linspace(ext[3], ext[2], sh[0]), f, [.4], colors="yellow", linewidths=1); h.boundary.plot(ax=ax, color="w", lw=.7); gpd.read_file(R + "shapefiles/nhd.gpkg", layer="flowlines").to_crs(E).plot(ax=ax, color="cyan", lw=.5); ax.set(xlim=ext[:2], ylim=ext[2:]); g.savefig(out, dpi=90, bbox_inches="tight")
