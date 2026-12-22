#!/usr/bin/env python3
"""Snow on the land outside the glaciers, imaged against modelled: by elevation band and along the mapped channels, for a Sentinel-2 stack from fetch_s2.py; monthly snow-covered fraction, the day half the band is bare, and the modelled upland's SWE: snow_truth.py <domain> <case/round_rerun/sample_n_label>."""
import glob, sys
import geopandas as gpd, netCDF4 as n, numpy as np, pandas as pd, rasterio
from sklearn.isotonic import IsotonicRegression; from rasterio.features import rasterize; from rasterio.transform import from_origin; from rasterio.warp import reproject, Resampling
pd.set_option("display.width", 230); pd.set_option("display.max_columns", 40)
dom, run = sys.argv[1], sys.argv[2]; R = f"data/domain_{dom}/"; nm = dom.split("_")[0]; S = np.load(R + "observations/imagery/s2_stack.npz"); X = S["x"]; D = pd.to_datetime(S["date"]).normalize(); E = int(S["epsg"]); c0 = int(S["cell"]) if "cell" in S else 20; T = from_origin(*S["origin"], c0, c0); sh = X.shape[2:]
def warp(f, how=Resampling.nearest):
    with rasterio.open(f) as r: o = np.full(sh, -9999.0); reproject(r.read(1).astype(float), o, src_transform=r.transform, src_crs=r.crs, src_nodata=r.nodata, dst_transform=T, dst_crs=f"EPSG:{E}", dst_nodata=-9999.0, resampling=how); return o
p = R + f"attributes/glaciers/domain_{nm}_domain_type.tif"; ty = warp(p) if glob.glob(p) else np.ones(sh); hs = gpd.read_file(R + f"shapefiles/catchment/{nm}_HRUs_elevation.shp").to_crs(E); hid = rasterize(zip(hs.geometry, hs.HRU_ID.astype(int)), sh, transform=T, fill=0)
g = lambda b: X[:, b].astype("float32"); G, RR, N, W, C = g(0), g(1), g(2), g(3), X[:, 4]
ndsi = (G - W) / np.maximum(G + W, 1); snow = (ndsi > .4) & (N > 1100); cloud = np.isin(C, (3, 8, 9, 10)) & ~(snow & (W < 1500)); ok = (G > 1) & (C > 0) & ~cloud & ~((G < 350) & (N < 700))  # deep shade cannot be told
up = (ty == 1) & (hid > 0); water = gpd.read_file(R + "shapefiles/nhd.gpkg", layer="flowlines").to_crs(E); water = water[water.ftype == 460]
import pyogrio; main = gpd.read_file(R + "shapefiles/nhd.gpkg", layer="reach").to_crs(E).buffer(40).union_all() if "reach" in pyogrio.list_layers(R + "shapefiles/nhd.gpkg")[:, 0] else gpd.GeoSeries([]).union_all(); Z = {f"band {h}": up & (hid == h) for h in sorted(set(hid[up]))}
ch = water.geometry.difference(main); Z["side channels"] = up & (rasterize([(q.buffer(12), 1) for q in ch if not q.is_empty], sh, transform=T, fill=0, all_touched=True) == 1); Z["all upland"] = up
print("areas km2", {k: round(m.sum() * c0 ** 2 / 1e6, 2) for k, m in Z.items()}); F = {}
for k, m in Z.items():
    c = ok[:, m].mean(1); f = np.where(c > .6, (snow & ok)[:, m].sum(1) / np.maximum(ok[:, m].sum(1), 1), np.nan); F[k] = pd.Series(f, index=D).dropna().groupby(level=0).mean()
F = pd.DataFrame(F); F.to_csv(R + "observations/imagery/s2_snow_fraction.csv"); print(len(F), "days imaged"); print("snow fraction by month, 2016-26"); print(F.groupby(F.index.month).mean().round(2).T.to_string())
d = n.Dataset([x for x in glob.glob(f"runs/{run}/output/*_day.nc") if "spinup" not in x][0]); t = pd.DatetimeIndex(pd.to_datetime(list(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True)))).round("h") - pd.Timedelta("1h"); t = t.normalize()
swe = np.ma.filled(d["scalarSWE_mean"][:, :, 0].astype(float), np.nan); A = np.ma.filled(d["DOMarea_mean"][:, :, 0].astype(float), np.nan); hru = np.ma.filled(d["hruId"][:], 0).tolist(); M = {f"band {h}": pd.Series(swe[:, hru.index(h)], index=t) for h in sorted(set(hid[up])) if h in hru}
L = {}
for k, m in M.items():
    J = pd.concat([F[k], m], axis=1, keys=["img", "swe"]).dropna(); J["mod"] = (J.swe > 20).astype(float); q = J[J.index.month.isin([4, 5, 6, 7])]
    for y, v in F[k].dropna().groupby(lambda q: q.year):
        v = v[(v.index.month >= 4) & ((v.index.month <= 8) | ((v.index.month == 9) & (v.index.day <= 10)))]
        if len(v) < 6: continue
        z0 = IsotonicRegression(increasing=False).fit_transform(v.index.dayofyear, v.values); i = np.where(z0 < .5)[0]  # snow only shrinks through the melt, so a lone misread scene does not set the date
        if len(i) == 0 or i[0] == 0: continue
        a, b = v.index[i[0] - 1], v.index[i[0]]; w = (z0[i[0] - 1] - .5) / max(z0[i[0] - 1] - z0[i[0]], 1e-6); z = m[str(y)]; z = z[(z.index.month >= 4)]; e = z.index[(z.values < 20)]
        pk = m[f"{y}-03":f"{y}-06"].max(); L[(k, y)] = {"half bare": (a + (b - a) * w).dayofyear, "gap days": (b - a).days, "model bare": e[0].dayofyear if len(e) else np.nan, "peak SWE": pk}
L = pd.DataFrame(L).T; L["model late by"] = L["model bare"] - L["half bare"]; print(L.round(0).to_string()); print(L.groupby(level=0).mean().round(1).to_string())
for k, v in L.groupby(level=0): v = v.dropna(subset=["half bare"]); yy = v.index.get_level_values(1).values.astype(float); print(k, "half-bare trend", round(np.polyfit(yy, v["half bare"], 1)[0] * 10, 1) if len(yy) > 4 else "", "days/decade")
