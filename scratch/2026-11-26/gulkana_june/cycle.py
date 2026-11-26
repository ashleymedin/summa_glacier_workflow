#!/usr/bin/env python3
"""Half-month mean discharge (m3 s-1) on gauged days, May-Oct, of reruns against the gauge.

    cycle.py <basin> <case>/<rerun folder>/<sample folder>=<label> ...
"""
import glob
import os
import sys

import netCDF4 as nc
import numpy as np
import pandas as pd

W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
sys.path.insert(0, W)
from plot_setup_runs import OBS  # noqa: E402

basin = sys.argv[1]
d, f = OBS[basin]
with nc.Dataset(os.path.join(W, d, f)) as g:
    t = pd.to_datetime(nc.num2date(g["time"][:], g["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))
    v = [k for k in g.variables if k not in ("time", "time_bnds") and g[k].ndim == 1][0]
    obs = pd.Series(np.ma.filled(g[v][:].astype(float), np.nan), index=t.normalize()).dropna()
cols = {"gauge": obs}
for a in sys.argv[2:]:
    run, label = a.split("=")
    case = run.split("/")[0]
    p = [x for x in glob.glob(os.path.join(W, "runs", run, "output", "*_timestep.nc")) if "spinup" not in x][0]
    with nc.Dataset(p) as h:
        th = pd.to_datetime(nc.num2date(h["time"][:], h["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))
        q = np.ma.filled(h["averageRoutedRunoff"][:, 0].astype(float), np.nan)
    area = float(np.sum(nc.Dataset(os.path.join(W, "runs", case, "summa_inputs", "attributes.nc"))["HRUarea"][:]))
    q = pd.Series(q * area, index=th.round("h")).resample("24h", offset="9h", label="right", closed="right").mean()
    q.index = pd.to_datetime(q.index.strftime("%Y-%m-%d"))
    cols[label] = q
df = pd.DataFrame(cols).dropna()
df = df[(df.index.month >= 5) & (df.index.month <= 10)]
key = df.index.month.astype(str).str.zfill(2) + np.where(df.index.day <= 15, "a", "b")
print(df.groupby(key).mean().round(1).to_string())
