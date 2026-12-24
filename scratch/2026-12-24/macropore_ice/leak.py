#!/usr/bin/env python3
"""Where a Slate rerun's upland still drains: by HRU, yearly drainage from the base, the bottom layers' yearly max temperature (C) and liquid, each year; monthly drainage of the basin: leak.py RUN ..."""
import glob, sys, numpy as np, pandas as pd, netCDF4 as nc
for r in sys.argv[1:]:
    f = lambda s: [x for x in glob.glob(f"{r}/output/*{s}.nc") if "spinup" not in x][0]
    with nc.Dataset(f("_day")) as d:
        t = pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)) - pd.Timedelta("12h"); wy = t.year + (t.month > 9)
        q = pd.DataFrame(np.ma.filled(d["scalarSoilDrainage_mean"][:, :9, 0].astype(float), np.nan) * 86400e3)
    s = "_timestep"; d = nc.Dataset(f(s)); k = 24
    if "mLayerTemp" not in d.variables: d = nc.Dataset(f("_day")); k = 1
    tt = pd.to_datetime(nc.num2date(d["time"][::k], d["time"].units, only_use_cftime_datetimes=False)); w2 = tt.year + (tt.month > 9)
    T = np.ma.filled(d["mLayerTemp"][::k, :, :9, 0], np.nan); T[(T < 100) | (T > 400)] = np.nan; n = np.isfinite(T).sum(1); a = np.arange(len(T))[:, None]; h = np.arange(9)
    print("\n" + r.split("sample_")[-1]); print("drainage mm by water year\n", q.groupby(wy).sum().round(0).astype(int).T.to_string())
    for j, nm in ((2, "2nd layer from base"), (1, "base layer")): print(f"warmest month of the {nm}, C\n", pd.DataFrame(T[a, n - j, h] - 273.16).groupby([w2, tt.month]).mean().groupby(level=0).max().round(1).T.to_string())
    m = q.groupby(t.month).mean().round(2); print("drainage mm/day by month\n", m.T.to_string())
