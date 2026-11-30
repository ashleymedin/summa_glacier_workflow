#!/usr/bin/env python3
"""Pareto fronts of the Slate snow-target searches: objectives (calibration, held-out) and snow parameters per front trial.
Usage: fronts.py slate_stream_lat/cheap_snow slate_stream_canopy/cheap_grace ..."""
import os
import sys

import netCDF4 as nc4
import numpy as np
import pandas as pd

RUNS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../runs")
PARS = ["frozenPrecipMultip@upland", "snowUnloadingCoeff", "refInterceptCapSnow", "kAnisotropic", "albedoDecayRate"]

pd.set_option("display.width", 220)
for run in sys.argv[1:]:
    case = run.split("/")[0]
    with nc4.Dataset(os.path.join(RUNS, run, "output", f"{case}_run0001_calibration.nc")) as d:
        names = ["".join(c.decode() for c in n if c).strip() for n in d["target_name"][:].data]
        obj = d["objective"][:]
        front = d["pareto_front"][:] == 1 if "pareto_front" in d.variables else np.ones(len(d["sample"]), bool)
        print(f"\n===== {run}: {d['objective'].dimensions} {obj.shape}, targets {names}")
        df = pd.DataFrame({p: d[p][:] for p in PARS if p in d.variables}, index=d["sample"][:])
        o = np.ma.filled(obj, np.nan)
        for i, n in enumerate(names):
            df[n] = o[:, i] if o.ndim == 2 else o[:, 0, i]
        df["failed"] = d["trial_failed"][:]
    print(f"{int(df.failed.sum())} failed; front {int(front.sum())}")
    print(df[front].sort_values(names[0]).round(3).to_string())
