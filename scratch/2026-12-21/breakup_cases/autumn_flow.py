#!/usr/bin/env python3
"""Each breakup valley gauge's daily flow kept only for 15 Sep - 30 Nov, the autumn recession flow_low scores (lower half of those days).

    autumn_flow.py  (as scratch/2026-12-09/stage2/autumn_flow.py)
"""
import os
import numpy as np, pandas as pd, xarray as xr

HERE = os.path.dirname(os.path.abspath(__file__))
GAUGES = {"SalchaValley": "15484000", "MatanuskaValley": "15284000"}
for dom, g in GAUGES.items():
    D = os.path.join(HERE, f"../../../data/domain_{dom}/observations/calibration")
    out = f"{D}/USGS_{g}_daily_flow_autumn.nc"
    with xr.open_dataset(f"{D}/USGS_{g}_daily_flow.nc", decode_times=False) as d:
        d = d.load()
    t = pd.to_datetime(xr.decode_cf(d[["time"]]).time.values) - pd.Timedelta("24h")   # stamps end each day
    md = t.month * 100 + t.day
    d["q_obs"] = d["q_obs"].where(xr.DataArray((md >= 915) & (md <= 1130), dims="time"))
    d["q_obs"].encoding = {"_FillValue": np.nan}
    d.attrs["comment"] = d.attrs.get("comment", "") + " Kept 15 Sep to 30 Nov only."
    if not os.path.exists(out):
        d.to_netcdf(out)
    q = d["q_obs"].values
    yrs = sorted(set(t[np.isfinite(q)].year))
    print(f"{dom} {g}: {int(np.isfinite(q).sum())} autumn days, {yrs[0] if yrs else '-'}-{yrs[-1] if yrs else '-'}")
