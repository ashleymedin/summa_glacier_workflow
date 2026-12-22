#!/usr/bin/env python3
"""Gulkana added-data flow against the gauge by month at a low and the picked upland snow multiplier: gulkana_flow.py"""
import netCDF4 as n, numpy as np, pandas as pd, glob
tm = lambda d: pd.to_datetime(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)); day = lambda t: (t - pd.Timedelta("9h30min")).normalize()
o = n.Dataset("data/domain_Gulkana/observations/calibration/USGS_15478040_daily_flow.nc"); O = pd.Series(np.ma.filled(o["q_obs"][:].astype(float), np.nan), index=day(tm(o)))
for s, l in ((261, "_rule"), (203, "_rule"), (434, "")):
    f = [x for x in glob.glob(f"runs/gulkana_added_10b/calibration_r16_s43_rerun/sample_{s}{l}/output/*_timestep.nc") if "spinup" not in x][0]; d = n.Dataset(f); y = n.Dataset(f.replace("_timestep", "_day")); A = np.ma.filled(y["DOMarea_mean"][0].astype(float), 0); A = A[A > 0].sum(); q = np.ma.filled(d["averageRoutedRunoff"][:].astype(float), 0).reshape(len(d["time"][:]), -1)[:, 0] * A
    J = pd.concat([pd.Series(q, index=day(tm(d))).groupby(level=0).mean(), O], axis=1, keys=["s", "o"]).dropna()
    for a, b in (("2005-10", "2015-09"), ("2015-10", "2026-09")):
        K = J[a:b]; g = K.groupby(K.index.month).agg(["mean", "size"]); print(s, a[:4], "sim/gauge", {int(m): round(r[("s", "mean")] / r[("o", "mean")], 2) for m, r in g.iterrows() if r[("o", "size")] > 60}, "all", round(K.s.sum() / K.o.sum(), 2), "NSE", round(1 - ((K.s - K.o) ** 2).sum() / ((K.o - K.o.mean()) ** 2).sum(), 2))
