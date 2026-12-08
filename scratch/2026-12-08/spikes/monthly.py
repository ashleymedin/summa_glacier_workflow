#!/usr/bin/env python3
"""Wolverine trial 133: sim/gauge flow and temperature bias by month, all days and flow_low's days."""
import os, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__)); WF = os.path.abspath(HERE + "/../../..")
sys.path.insert(0, WF)
import numpy as np, pandas as pd, netCDF4 as nc
from plot_setup_runs import OBS, series
out = f"{WF}/runs/wolverine_stream_delta/stream_r12aq_rerun/sample_133_aq/output"
h = nc.Dataset([f for f in glob.glob(out + "/*_timestep.nc") if "spinup" not in f][0])
t = pd.to_datetime(nc.num2date(h["time"][:], h["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True)).round("h")
q = pd.Series(np.ma.filled(h["Q_reach"][:, 0, 0].astype(float), np.nan), index=t).resample("24h", offset="9h", label="right", closed="right").mean()
q.index = pd.to_datetime(q.index.strftime("%Y-%m-%d"))
qo = series(os.path.join(WF, OBS["wolverine"][0], OBS["wolverine"][1]), "q_obs").resample("D").mean()
d = pd.DataFrame({"o": qo, "s": q})["2005-10-01":"2022-09-30"].dropna()
low = d[d.o <= d.o.quantile(0.3)]
for n, x in (("all days", d), ("flow_low days", low)):
    g = x.groupby(x.index.month)
    print(n, "sim/obs of mean by month:", {m: round(float(v), 2) for m, v in (g.s.mean() / g.o.mean()).items()})
r = np.corrcoef(low.s, low.o)[0, 1]; a = low.s.std() / low.o.std(); b = low.s.mean() / low.o.mean()
print(f"flow_low: KGE {1-np.sqrt((r-1)**2+(a-1)**2+(b-1)**2):.3f} r {r:.2f} alpha {a:.2f} beta {b:.2f} n {len(low)}")
v = [k for k in nc.Dataset([f for f in glob.glob(out + "/*_day.nc") if "spinup" not in f][0]).variables]
print(v)
