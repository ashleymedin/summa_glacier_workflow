#!/usr/bin/env python3
"""Late-summer snow and ice area inside a basin by GRU, the least of each year's clear Sentinel-2 scenes, against the modelled glacier area: ice_area.py <domain> <case/round_rerun/sample_n_label>."""
import glob, sys
import geopandas as gpd, netCDF4 as n, numpy as np, pandas as pd
from rasterio.features import rasterize; from rasterio.transform import from_origin
import rasterio; from rasterio.warp import reproject, Resampling
dom, run = sys.argv[1:3]; nm = dom.split("_")[0]; R = f"data/domain_{dom}/"; S = np.load(R + "observations/imagery/s2_stack.npz"); X, D, E = S["x"], pd.to_datetime(S["date"]), int(S["epsg"]); c = int(S["cell"]) if "cell" in S else 20; T = from_origin(*S["origin"], c, c); sh = X.shape[2:]
h = gpd.read_file(R + f"shapefiles/catchment/{nm}_HRUs_elevation.shp").to_crs(E); g = rasterize(zip(h.geometry, h.GRU_ID.astype(int)), sh, transform=T, fill=0); ty = np.zeros(sh)
with rasterio.open(R + f"attributes/glaciers/domain_{nm}_domain_type.tif") as r: reproject(r.read(1).astype(float), ty, src_transform=r.transform, src_crs=r.crs, dst_transform=T, dst_crs=f"EPSG:{E}", resampling=Resampling.nearest)
gl = np.isin(ty, (2, 3, 4)); O = []
for d, x in zip(D, X):
    if d.month not in (8, 9, 10): continue
    m = g > 0; bad = np.isin(x[4], (0, 3, 8, 9, 10)) & ~((x[0].astype(float) - x[3]) / np.maximum(x[0].astype(float) + x[3], 1) > .5)
    if bad[m & gl].mean() > .05: continue
    a, w = x[0].astype(float), x[3].astype(float); i = ((a - w) / np.maximum(a + w, 1) > .4) & (x[2] > 1100); O.append({"date": d, "in start glacier": (i & gl & m).sum(), "outside": (i & ~gl & m).sum(), **{f"GRU {k}": (i & gl & (g == k)).sum() for k in sorted(set(g[m]))}})
O = pd.DataFrame(O); O = O.set_index('date').mul(c * c / 1e6).reset_index(); k = O.groupby(O.date.dt.year)["in start glacier"].idxmin(); print("start glacier km2", {j: round((gl & (g == j)).sum() * c * c / 1e6, 2) for j in sorted(set(g[g > 0]))}); print(O.loc[k].round(2).to_string(index=False))
d = n.Dataset([x for x in glob.glob(f"runs/{run}/output/*_day.nc") if "spinup" not in x][0]); t = n.num2date(d["time"][:], d["time"].units); ty = np.ma.filled(d["domType"][:], -1); A = np.ma.filled(d["DOMarea_mean"][:].astype(float), 0) * np.isin(ty, (2, 3, 4)); gi = n.Dataset(f"runs/{run.split('/')[0]}/summa_inputs/attributes.nc")["hru2gruId"][:]
s = pd.DataFrame({f"model GRU {q}": A[:, gi == q].sum((1, 2)) / 1e6 for q in sorted(set(gi.tolist()))}, index=[q.year if q.month == 9 else -1 for q in t]); s = s[s.index > 2004].groupby(level=0).mean(); s["model"] = s.sum(axis=1); print(s.loc[[y for y in s.index if y in (2005, 2010) or y >= 2016]].round(2).to_string())
