#!/usr/bin/env python3
"""A rerun's autumn water on the gauge's low-flow days: routed runoff against the gauge, and its parts over the basin (m3 s-1) -
aquifer baseflow, the glacier's routed outflow, the rest of the surface runoff, glacier melt, rain and snow by domain type.
Lower half of the gauge's 15 Sep - 30 Nov days, WY2006 on, by month.

    autumn_parts.py RUN_DIR OBS_FILE [Q_VAR]     Q_VAR: averageRoutedRunoff (default) or a mizuRoute reach index as reach:<i>
"""
import glob, sys
import netCDF4 as nc, numpy as np, pandas as pd

run, obs = sys.argv[1], sys.argv[2]
qvar = sys.argv[3] if len(sys.argv) > 3 else "averageRoutedRunoff"
when = lambda ds: pd.to_datetime(nc.num2date(ds["time"][:], ds["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))
o = nc.Dataset(obs)
ob = pd.Series(np.ma.filled(o["q_obs"][:].astype(float), np.nan).ravel(), index=when(o).normalize()).groupby(level=0).mean()
d = nc.Dataset(glob.glob(f"{run}/output/*sample000001_day.nc")[0])
t = when(d).normalize()
A = np.ma.filled(d["DOMarea_mean"][:], 0.0).clip(0)
dt = np.ma.filled(d["domType"][:], -1)
area = float(A[-1].sum())
at = nc.Dataset(glob.glob(f"{run}_settings/attributes.nc")[0])
hru_gru, hru_area = np.asarray(at["hru2gruId"][:]), np.asarray(at["HRUarea"][:], float)
w = np.array([hru_area[hru_gru == g].sum() for g in np.asarray(at["gruId"][:])])  # each GRU's area (m2), in the output's order
S = lambda x: pd.Series(x, index=t).groupby(level=0).mean()
G = lambda v: S((np.ma.filled(d[v][:], 0.0) * w).sum(axis=1))
ts = nc.Dataset(glob.glob(f"{run}/output/*sample000001_timestep.nc")[0])
if qvar.startswith("reach:"):
    q = pd.Series(np.ma.filled(ts["Q_reach"][:, int(qvar[6:]), 0], np.nan), index=when(ts)).resample("D").mean()
else:
    q = pd.Series((np.ma.filled(ts["averageRoutedRunoff"][:], np.nan).reshape(len(ts["time"]), -1) * w).sum(axis=1), index=when(ts)).resample("D").mean()
parts = {"obs": ob, "model": q, "base": G("basin__AquiferBaseflow_mean"), "glac": G("glacierRoutedRunoff_mean"),
         "surf": G("basin__SurfaceRunoff_mean"), "gmelt": S((np.ma.filled(d["scalarGlacierMelt_mean"][:], 0.0) * A).sum(axis=(1, 2)))}
for ty, name in ((1, "rain_up"), (2, "rain_gl"), (3, "rain_db")):
    parts[name] = S((np.ma.filled(d["scalarRainfall_mean"][:], 0.0) * A * (dt == ty) * 1e-3).sum(axis=(1, 2)))
df = pd.DataFrame(parts).dropna(subset=["obs", "model"])
df = df[df.index >= "2005-10-01"]
a = df[((df.index.month == 9) & (df.index.day >= 15)) | df.index.month.isin([10, 11])]
low = a[a.obs <= a.obs.median()]
print(f"basin {area / 1e6:.1f} km2; low half: model {low.model.mean():.2f} / gauge {low.obs.mean():.2f} = x{low.model.mean() / low.obs.mean():.1f}")
print(low.groupby(low.index.month).mean().round(2).assign(days=low.groupby(low.index.month).size()).to_string())
