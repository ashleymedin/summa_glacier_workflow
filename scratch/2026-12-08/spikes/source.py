#!/usr/bin/env python3
"""Basin runoff parts by month in a stream rerun: aquifer baseflow, glacier-routed runoff, the rest of the routed runoff."""
import glob, os, sys
import numpy as np, pandas as pd, netCDF4 as nc
WF = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/../../..")
for spec in sys.argv[1:]:
    case, rerun, suf = spec.split(":")
    h = nc.Dataset([f for f in glob.glob(f"{WF}/runs/{case}/{rerun}/sample_{suf}/output/*_day.nc") if "spinup" not in f][0])
    t = pd.to_datetime(nc.num2date(h["time"][:], h["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))
    for k in ("basin__AquiferBaseflow_mean", "glacierRoutedRunoff_mean", "basin__SurfaceRunoff_mean", "scalarStreamLatInflow_mean", "scalarStreamOutflow_mean", "scalarAquiferStorage_mean"):
        v = h[k]; a = np.ma.filled(v[:].astype(float), np.nan)
        s = pd.Series(a.reshape(len(t), -1).mean(axis=1) if a.ndim > 1 else a, index=t)
        print(suf, k, v.dimensions, getattr(v, "units", ""), " ".join(f"{m}:{x:.3g}" for m, x in s.groupby(s.index.month).mean().items()))
