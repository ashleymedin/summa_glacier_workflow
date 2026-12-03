#!/usr/bin/env python3
"""Glacier stream reruns before (c01) and after (pf) the permafrost start: the driver's objectives (discharge KGE, water RMSE,
mass-balance RMSE) and, for --aligned reruns, the water RMSE in May-Jun and Jul-Sep and the mean June bias.

    pair_scores.py <case>:<rerun>:<trial> ...   e.g. wolverine_stream_delta:calibration_final_rerun:420
"""
import glob
import os
import sys

import netCDF4 as nc
import numpy as np

WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, WF)
from plot_slate_runs import aligned, rmse

print(f"{'run':40s} {'Q KGE':>6s} {'T RMSE':>6s} {'MB RMSE':>7s} {'May-Jun':>7s} {'Jul-Sep':>7s} {'Jun bias':>8s}")
for arg in sys.argv[1:]:
    case, run, trial = arg.split(":")
    for lab in os.environ.get("LABELS", "c01 pf").split():
        out = os.path.join(WF, "runs", case, run, f"sample_{trial}_{lab}", "output")
        cal = glob.glob(os.path.join(out, "*_calibration.nc"))
        if not cal:
            print(f"{case} {trial}_{lab}: no output")
            continue
        with nc.Dataset(cal[0]) as d:
            names = [n.strip() for n in nc.chartostring(d["target_name"][:])]
            obj = dict(zip(names, np.asarray(d["objective"][0])))
        if obj["discharge"] > 1e30:
            print(f"{case} {trial}_{lab}: running")
            continue
        g = lambda k: obj.get(k, np.nan)
        row = f"{case + ' ' + trial + '_' + lab:40s} {g('discharge'):6.3f} {g('stream_temperature'):6.2f} {g('mass_balance'):7.0f}"
        try:
            t = aligned(case, run, f"{trial}_{lab}").get("stream_temperature")
            m = t.index.month
            jun = t[m == 6].dropna()
            row += f" {rmse(t[(m >= 5) & (m <= 6)]):7.2f} {rmse(t[(m >= 7) & (m <= 9)]):7.2f} {(jun.sim - jun.obs).mean():+8.2f}"
        except (IndexError, OSError, AttributeError):
            pass
        print(row)
