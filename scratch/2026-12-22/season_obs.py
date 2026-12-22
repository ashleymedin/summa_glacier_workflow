#!/usr/bin/env python3
"""Monthly water temperature and discharge at Wolverine's gauge against a rerun, by year, to see which years carry the seasonal misfit: season_obs.py <rerun folder>."""
import glob, sys
import netCDF4 as n, numpy as np, pandas as pd
OBS = "data/domain_Wolverine/observations/calibration/"
def dt(d): return pd.DatetimeIndex(pd.to_datetime(list(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))).round("h")).normalize()
def obs(f):
    d = n.Dataset(f); v = [k for k in d.variables if d[k].ndim and d[k].dtype.kind == "f" and not k.startswith("time") and "time" in d[k].dimensions][0]
    s = pd.Series(np.ma.filled(d[v][:].astype(float).ravel(), np.nan), index=dt(d)); print(f, v, getattr(d[v], "units", "?")); return s.groupby(level=0).mean()
T = obs(OBS + "USGS_15236900_daily_temperature.nc"); T = T - 273.15 if T.mean() > 200 else T
q = [f for f in glob.glob(OBS + "*.nc") if "temp" not in f and ("discharge" in f or "flow" in f)]; print(q)
Q = obs(q[0])
h = n.Dataset([x for x in glob.glob(sys.argv[1] + "/output/*_timestep.nc") if "spinup" not in x][0]); i = dt(h)
S = pd.DataFrame({k: np.ma.filled(h[k][:].astype(float), np.nan).reshape(len(i), -1)[:, -1] for k in ("T_reach", "Q_reach", "ice_reach")}, index=i).groupby(level=0).mean()
S["T_reach"] -= 273.15
d = pd.concat([T.rename("To"), Q.rename("Qo"), S], axis=1); d = d[d.To.notna()]
g = d.groupby([d.index.month]); print(g.agg(["mean"]).round(2).assign(n=g.size()).to_string())
p = d.assign(b=d.T_reach - d.To).pivot_table(index=d.index.year, columns=d.index.month, values=["To", "b"]); print(p.round(1).to_string())
print(d.pivot_table(index=d.index.year, columns=d.index.month, values="To", aggfunc="count").to_string())
