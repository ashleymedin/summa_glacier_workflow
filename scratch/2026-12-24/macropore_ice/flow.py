#!/usr/bin/env python3
"""Glacier-basin reruns against the gauge: NSE and volume by period, flow by month (m3/s), upland drainage and runoff (mm/yr) and the last score of each target: flow.py RUN ... (the first is the control)"""
import glob, os, sys, numpy as np, pandas as pd, netCDF4 as nc
W = os.path.abspath(__file__).rsplit("/scratch/", 1)[0]; G = {"wolverine": ("Wolverine", "15236900"), "gulkana": ("Gulkana", "15478040"), "lemon": ("LemonCreek", "15052000")}
day = lambda d: pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False))
b = G[sys.argv[1].split("runs/")[-1].split("_")[0]]
with nc.Dataset(f"{W}/data/domain_{b[0]}/observations/calibration/USGS_{b[1]}_daily_flow.nc") as d: o = pd.Series(np.ma.filled(d["q_obs"][:].astype(float), np.nan).ravel(), day(d).normalize())
o = o.where(o >= 0); M = {}
for r in sys.argv[1:]:
    n = r.split("sample_")[-1]; f = lambda s: [x for x in glob.glob(f"{r}/output/*{s}.nc") if "spinup" not in x][0]
    with nc.Dataset(r.rstrip("/") + "_settings/attributes.nc") as a: g = a["gruId"][:]; w = np.array([a["HRUarea"][:][a["hru2gruId"][:] == k].sum() for k in g])
    with nc.Dataset(f("_timestep")) as d: q = pd.Series(np.ma.filled(d["averageRoutedRunoff"][:], np.nan).reshape(d.dimensions["time"].size, -1) @ w, day(d) - pd.Timedelta("1h"))
    x = pd.concat([q.groupby(q.index.normalize()).mean(), o], axis=1, keys=["s", "o"]).dropna(); t = [n]
    for p, y in (("cal", x[:"2015-09-30"]), ("eval", x["2015-10-01":])):
        if len(y): t.append(f"{p} NSE {1 - ((y.s - y.o)**2).sum() / ((y.o - y.o.mean())**2).sum():.3f} volume {y.s.sum() / y.o.sum():.3f}")
    with nc.Dataset(glob.glob(f"{r}/output/*_calibration.nc")[0]) as d: t.append("scores " + " ".join(f"{v:.4g}" for v in np.ma.filled(d["objective"][:], np.nan).ravel()) + f" ({d['objective'].target})")
    with nc.Dataset(f("_day")) as d:
        for v in ("scalarSoilDrainage", "scalarSurfaceRunoff"):
            if v + "_mean" in d.variables: y = np.ma.filled(d[v + "_mean"][:, :, 0].astype(float), np.nan); y[np.abs(y) > 900] = np.nan; t.append(f"{v[6:]} {np.round(np.nanmean(y, 0) * 31.557e9).astype(int).tolist()}")
    print("  ".join(t)); M["gauge"] = x.o.groupby(x.index.month).mean(); M[n] = x.s.groupby(x.index.month).mean()
print(pd.DataFrame(M).round(2).T.to_string())
