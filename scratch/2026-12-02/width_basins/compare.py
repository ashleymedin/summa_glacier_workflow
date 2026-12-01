#!/usr/bin/env python3
"""Water temperature at the gauge (outlet reach, daily mean of T_reach) against USGS, for runs side by side: monthly means over the
gauge's days, RMSE by year range, and the outlet discharge.

    python scratch/2026-12-02/width_basins/compare.py OBS_NC RUN_OUTPUT[:label] ...
"""
import glob
import sys

import netCDF4 as nc
import numpy as np
import pandas as pd
import xarray as xr

obs = xr.open_dataset(sys.argv[1])["t_obs"].to_series().dropna()
obs.index = obs.index.normalize()
cols, q = {}, {}
for spec in sys.argv[2:]:
    out, _, lab = spec.partition(":")
    h = nc.Dataset([f for f in glob.glob(f"{out}/*_timestep.nc") if "spinup" not in f][0])
    t = pd.to_datetime(nc.num2date(h["time"][:], h["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))
    j = int(np.argmax(np.asarray(h["upArea"][:])))
    T = pd.Series(np.ma.filled(h["T_reach"][:, j].astype(float), np.nan) - 273.15, index=t).resample("D").mean()
    Q = pd.Series(np.ma.filled(h["Q_reach"][:, j, 0].astype(float), np.nan), index=t).resample("D").mean()
    cols[lab or out] = T; q[lab or out] = Q
m = pd.DataFrame(cols)
d = pd.concat([obs.rename("obs"), m], axis=1).dropna()
pd.set_option("display.width", 250)
print("monthly mean water temperature on the gauge's days (C)")
print(d.groupby(d.index.month).mean().round(2).T.to_string())
print("days", d.groupby(d.index.month).size().to_dict())
print("\nRMSE (K)")
for a, b in (("2005-10-01", "2015-09-30"), ("2015-10-01", "2026-09-30"), ("2005-10-01", "2026-09-30")):
    s = d[a:b]
    if len(s):
        print(f"  {a[:4]}-{b[:4]} n={len(s):5d} " + "  ".join(f"{c}: {np.sqrt(((s[c] - s.obs) ** 2).mean()):.2f}" for c in m.columns))
Q = pd.DataFrame(q).loc[d.index]
print("\nmonthly mean outlet discharge on those days (m3/s)")
print(Q.groupby(Q.index.month).mean().round(2).T.to_string())
