#!/usr/bin/env python3
"""Thaw depth (m, warmest day, by water year) and soil liquid by layer in August, HRUs 3 and 7: thaw.py RUN_FOLDER[...]"""
import glob, sys, numpy as np, pandas as pd, xarray as xr
for run in sys.argv[1:]:
    H = xr.open_dataset(glob.glob(f"{run}/output/*000001_timestep.nc")[0] if glob.glob(f"{run}/output/*000001_timestep.nc") else [x for x in glob.glob(f"{run}/output/*_timestep.nc") if "spinup" not in x][0]).isel(dom=0, time=slice(None, None, 24)); t = pd.to_datetime(H.time.values); wy = t.year + (t.month > 9)
    for h in (3, 7):
        i = list(H.hruId.values).index(h); q = {}
        for v in ("mLayerTemp", "mLayerVolFracLiq", "iLayerAdvectiveFlux"):
            x = H[v].isel(hru=i).values; x = np.where(np.abs(x) < 9000, x, np.nan); n = np.isfinite(x).sum(1); m = 9 if v[0] == "i" else 8; q[v] = x[np.arange(len(x))[:, None], np.maximum(n, m)[:, None] - m + np.arange(m)]
        th = pd.Series((np.where(q["mLayerTemp"] > 273.16, 1, 0) * [.02, .08, .15, .25, .5, .5, 1., 1.5]).sum(1), t)
        print(run.split("477_")[-1], "HRU", h, "thaw", th.groupby(wy).max().round(2).tolist(), "Aug liquid", q["mLayerVolFracLiq"][t.month == 8].mean(0).round(2).tolist(), "Aug T", (q["mLayerTemp"][t.month == 8].mean(0) - 273.16).round(1).tolist())
