#!/usr/bin/env python3
"""Wolverine's ice front along the reach's path, imaged and modelled: distance above the gauge of the lowest cell of the main ice body (cells within 150 m of the path), its bed height, and the bed's height gained per year: front.py [Sentinel stack.npz]."""
import glob, sys
import geopandas as gpd, netCDF4 as n, numpy as np, pandas as pd, rasterio
from scipy import ndimage; from scipy.spatial import cKDTree
R = "data/domain_Wolverine/"; N = R + "shapefiles/nhd.gpkg"
lo, up = (gpd.read_file(N, layer=k).geometry[0] for k in ("reach", "reach_bed")); a = np.array([lo.interpolate(lo.length - s).coords[0] for s in np.arange(0, lo.length, 10)]); b = np.array([up.interpolate(up.length - s).coords[0] for s in np.arange(0, up.length, 10)])
P = np.r_[a, b]; s = np.r_[np.arange(len(a)) * 10, lo.length + np.arange(len(b)) * 10]; K = cKDTree(P)
with rasterio.open(R + "attributes/elevation/dem/domain_Wolverine_bedrock_elv_utm.tif") as f: Z, zt = f.read(1), f.transform
def bed(x, y): c, r = ~zt * (x, y); return Z[np.clip(np.asarray(r).astype(int), 0, Z.shape[0] - 1), np.clip(np.asarray(c).astype(int), 0, Z.shape[1] - 1)]
def front(ice, tr):
    l, k = ndimage.label(ice, np.ones((3, 3)));
    if k == 0: return None
    l = l == 1 + np.argmax(np.bincount(l.ravel())[1:]); r, c = np.where(l); x, y = tr * (c + .5, r + .5); d, i = K.query(np.c_[x, y]); m = d < 150; j = i[m][np.argsort(s[i[m]])[:3]]; q = np.argsort(s[i[m]])[0]; return s[j].mean(), bed(x[m][q], y[m][q])
O = {}
for f in sorted(glob.glob(R + "observations/imagery/imagery_*.tif")):
    with rasterio.open(f) as g: c, t = g.read(1), g.transform
    O[f[-14:-4]] = front((c == 1) | (c == 3), t)
print("imaged"); print(pd.DataFrame(O, index=["m above gauge", "bed m"]).T.round(0).to_string())
at = n.Dataset("runs/wolverine_stream_delta/summa_inputs/attributes.nc"); B = np.ma.filled(at["bed_elev"][:].squeeze().astype(float), np.nan); rd = np.ma.filled(at["reachDist"][:].squeeze().astype(float), -1)
o = n.Dataset([x for x in glob.glob("runs/wolverine_stream_delta/onestage_s43_rerun/sample_1048_heat/output/*_annual.nc") if "spinup" not in x][0]); H = np.ma.filled(o["surface_elev"][:].squeeze().astype(float), np.nan) - B; M = {}
for k, q in enumerate(n.num2date(o["time"][:], o["time"].units)):  # the path's own cells, as SUMMA's growing reach reads them
    m = (rd > 0) & (H[k] > 1); i = np.argmin(np.where(m, rd, 1e9)); M[q.year] = rd.ravel()[i], B.ravel()[i]
print("modelled, 1 October"); print(pd.DataFrame(M, index=["m above gauge", "bed m"]).round(0).to_string())
if len(sys.argv) > 1:
    from rasterio.transform import from_origin
    S = np.load(sys.argv[1]); X = S["x"].astype(float); D = pd.to_datetime(S["date"]); t = from_origin(*S["origin"], 20, 20); r = []
    for d, x in zip(D, X):
        if d.month not in (8, 9) or (x[4] == 0).mean() > .2 or np.isin(x[4], (8, 9, 10, 3)).mean() > .15: continue
        g, w = x[0], x[3]; v = front(((g - w) / np.maximum(g + w, 1) > .4) & (x[2] > 1200) & (g > 1), t); r.append((d, *v)) if v else None
    Q = pd.DataFrame(r, columns=["date", "front", "bed"]); print(Q.groupby(Q.date.dt.year).agg({"front": ["median", "max", "size"], "bed": ["median", "max"]}).round(0).to_string())
