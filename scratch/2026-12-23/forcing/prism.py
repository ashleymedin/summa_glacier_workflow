#!/usr/bin/env python3
"""PRISM's 1981-2010 Alaska precipitation normals on each basin's HRUs against the forcing the added-data and general setups run on (WY2006-2026, before any multiplier) and the gauge's runoff: prism.py"""
import glob, os, warnings; warnings.filterwarnings("ignore")
import geopandas as gpd, netCDF4 as n, numpy as np, pandas as pd, rasterio, rasterio.mask
B = {"Wolverine": ("Wolverine", "wolverine_added_10b", "wolverine_general", "15236900"), "Gulkana": ("Gulkana", "gulkana_added_10b", "gulkana_general", "15478040"), "Lemon": ("LemonCreek_grus", "lemon_grus_snow", "lemon_general_grus", "15052000"), "Slate": ("SlateCreek", "slate_added", "slate_general", "15564879")}
def hrus(b, H):
    with rasterio.open("data/external/PRISM_AK/PRISM_ppt_ak_1981_2010.tif") as r:
        crs = r.crs; o = []
        for g in H.to_crs(crs).geometry.translate(360):  # the grid runs 172-237 E
            a, _ = rasterio.mask.mask(r, [g], crop=True, all_touched=True, filled=False, indexes=b); o.append(float(a.mean()))
    return np.array(o)
for b, (dom, add, gen, st) in B.items():
    H = gpd.read_file(glob.glob(f"data/domain_{dom}/shapefiles/catchment/*_HRUs_elevation.shp")[0]).sort_values("HRU_ID"); ar = H.to_crs(3338).area.values; w = ar / ar.sum(); P = np.array([hrus(m, H) for m in range(1, 13)]); an = hrus(13, H)
    print(f"\n== {b}: PRISM annual by HRU {an.round().tolist()} basin {an @ w:.0f} mm; months {(P @ w).round().tolist()}")
    for lab, c in (("added", add), ("general", gen)):
        p = f"runs/{c}/forcing_path.txt"; F = open(p).read().strip() if os.path.exists(p) else f"runs/{c}/forcing"; R = {}
        for f in sorted(glob.glob(F + "/*.nc")):
            with n.Dataset(f) as d: t = n.num2date(d["time"][0], d["time"].units); q = np.ma.filled(d["pptrate"][:, :len(w)].astype(float), 0); R[(t.year, t.month)] = q.sum(0) * 3600
        X = pd.DataFrame(R).T; X = X[[(y, m) >= (2005, 10) for y, m in X.index]]; M = X.groupby(level=1).mean().values; print(f"  {lab:8s} by HRU {M.sum(0).round().tolist()} basin {M.sum(0) @ w:.0f}; PRISM/forcing by month {((P @ w) / (M @ w)).round(2).tolist()} year {an @ w / (M.sum(0) @ w):.2f}")
    o = n.Dataset(f"data/domain_{dom.split('_')[0]}/observations/calibration/USGS_{st}_daily_flow.nc"); v = pd.Series(np.ma.filled(o["q_obs"][:].astype(float), np.nan), index=pd.to_datetime(n.num2date(o["time"][:], o["time"].units, only_use_cftime_datetimes=False))); g = v.groupby(v.index.month).agg(["mean", "size"]); print("  gauge runoff, mm by month with record", {int(m): round(r["mean"] * 86400 * 30.44 / ar.sum() * 1000) for m, r in g.iterrows() if np.isfinite(r["mean"])}, "sum", round(sum(r["mean"] * 86400 * 30.44 / ar.sum() * 1000 for _, r in g.iterrows() if np.isfinite(r["mean"]))))
