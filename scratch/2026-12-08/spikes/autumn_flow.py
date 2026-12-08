#!/usr/bin/env python3
"""Wolverine gauge flow kept only for 15 Sep - 30 Nov, the autumn recession stage 2's flow_low scores, and trial 133's score on it."""
import os, runpy
import numpy as np, pandas as pd, xarray as xr
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "../../../data/domain_Wolverine/observations/calibration")
with xr.open_dataset(f"{D}/USGS_15236900_daily_flow.nc", decode_times=False) as d:
    d = d.load(); t = pd.to_datetime(xr.decode_cf(d[["time"]]).time.values) - pd.Timedelta("24h")   # stamps end each day
    md = t.month * 100 + t.day
    d["q_obs"] = d["q_obs"].where(xr.DataArray((md >= 915) & (md <= 1130), dims="time"))
    d["q_obs"].encoding = {"_FillValue": np.nan}
    d.attrs["comment"] += " Kept 15 Sep to 30 Nov only."
    d.to_netcdf(f"{D}/USGS_15236900_daily_flow_autumn.nc")
q = d["q_obs"].values
print("days kept", int(np.isfinite(q).sum()))
m = runpy.run_path(os.path.join(HERE, "monthly.py"))   # trial 133's daily model and gauge flow
x = m["d"][((m["d"].index.month == 9) & (m["d"].index.day >= 15)) | m["d"].index.month.isin([10, 11])]
x = x[x.o <= x.o.quantile(0.5)]
r, a, b = np.corrcoef(x.s, x.o)[0, 1], x.s.std() / x.o.std(), x.s.mean() / x.o.mean()
print(f"133 autumn low half: n {len(x)} KGE {1 - np.sqrt((r-1)**2 + (a-1)**2 + (b-1)**2):.3f} r {r:.2f} alpha {a:.2f} beta {b:.2f}")
