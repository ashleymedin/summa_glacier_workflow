#!/usr/bin/env python3
"""A rerun's monthly mean flow against the gauge on the gauge's days, WY2006 on, with the parts over the basin (m3 s-1):
aquifer baseflow, the glacier's routed outflow, glacier melt, and rain and snow over the upland and the glaciers (GRU-area weighted).

    monthly_flow.py RUN_DIR OBS_FILE
"""
import glob, sys
import netCDF4 as nc, numpy as np, pandas as pd

run, obs = sys.argv[1], sys.argv[2]
when = lambda ds: pd.to_datetime(nc.num2date(ds["time"][:], ds["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))
o = nc.Dataset(obs)
ob = pd.Series(np.ma.filled(o["q_obs"][:].astype(float), np.nan).ravel(), index=when(o).normalize()).groupby(level=0).mean()
d = nc.Dataset(glob.glob(f"{run}/output/*sample000001_day.nc")[0])
t = when(d).normalize()
A = np.ma.filled(d["DOMarea_mean"][:], 0.0).clip(0)
dt = np.ma.filled(d["domType"][:], -1)
at = nc.Dataset(glob.glob(f"{run}_settings/attributes.nc")[0])
hg, ha = np.asarray(at["hru2gruId"][:]), np.asarray(at["HRUarea"][:], float)
w = np.array([ha[hg == g].sum() for g in np.asarray(at["gruId"][:])])
S = lambda x: pd.Series(x, index=t).groupby(level=0).mean()
G = lambda v: S((np.ma.filled(d[v][:], 0.0) * w).sum(axis=1))
ts = nc.Dataset(glob.glob(f"{run}/output/*sample000001_timestep.nc")[0])
q = pd.Series((np.ma.filled(ts["averageRoutedRunoff"][:], np.nan).reshape(len(ts["time"]), -1) * w).sum(axis=1), index=when(ts)).resample("D").mean()
P = lambda v, ty: S((np.ma.filled(d[v][:], 0.0) * A * (dt == ty) * 1e-3).sum(axis=(1, 2)))
df = pd.DataFrame({"obs": ob, "model": q, "base": G("basin__AquiferBaseflow_mean"), "glac": G("glacierRoutedRunoff_mean"),
                   "gmelt": S((np.ma.filled(d["scalarGlacierMelt_mean"][:], 0.0) * A).sum(axis=(1, 2))),
                   "rain_up": P("scalarRainfall_mean", 1), "snow_up": P("scalarSnowfall_mean", 1),
                   "rain_gl": P("scalarRainfall_mean", 2), "snow_gl": P("scalarSnowfall_mean", 2)}).dropna(subset=["obs", "model"])
df = df[df.index >= "2005-10-01"]
m = df.groupby(df.index.month).mean().round(2).assign(days=df.groupby(df.index.month).size())
print(m.to_string()); print(f"all gauge days: model {df.model.mean():.2f} / gauge {df.obs.mean():.2f}")
