#!/usr/bin/env python3
"""Monthly mean water temperature at the gauge (last reach), simulated and observed on the same days, from a rerun folder and the gauge's temperature file: monthly_temp.py <rerun sample folder> <obs.nc>."""
import glob, sys
import netCDF4 as n, numpy as np, pandas as pd
def tdates(t, u): return pd.DatetimeIndex(pd.to_datetime(list(n.num2date(t, u, only_use_cftime_datetimes=False, only_use_python_datetimes=True))).round("h").strftime("%Y-%m-%d"))
f = [x for x in glob.glob(sys.argv[1] + "/output/*_timestep.nc") if "spinup" not in x][0]
h = n.Dataset(f)
sim = pd.Series(np.ma.filled(h["T_reach"][:].astype(float), np.nan)[:, -1] - 273.15, index=tdates(h["time"][:], h["time"].units)).groupby(level=0).mean()
o = n.Dataset(sys.argv[2]); v = [k for k in o.variables if k not in ("time", "time_bnds") and o[k].ndim == 1 or o[k].ndim == 2 and k not in ("time", "time_bnds")][0]
obs = pd.Series(np.ma.filled(o[v][:].astype(float).ravel(), np.nan), index=tdates(o["time"][:], o["time"].units)).groupby(level=0).mean()
if obs.mean() > 200: obs = obs - 273.15
d = pd.concat([obs, sim], axis=1, keys=["obs", "sim"]).dropna()
m = d.groupby(d.index.month).mean(); m["bias"] = m.sim - m.obs
print(f"{len(d)} days, {d.index.min().date()} to {d.index.max().date()}; RMSE {np.sqrt(((d.sim - d.obs) ** 2).mean()):.2f} K")
print(m.round(2).to_string()); print("peak month obs", m.obs.idxmax(), "sim", m.sim.idxmax())
