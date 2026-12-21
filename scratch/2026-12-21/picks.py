#!/usr/bin/env python3
"""Balanced pick (span-scaled nearest to the front's ideal) of each finished 16/16t search and its calibration and held-out scores, from the evaluation tables."""
import glob, os, sys
import numpy as np, pandas as pd
RUNS = os.path.join(os.path.dirname(__file__), "..", "..", "runs")
MAX = ("discharge", "snotel_swe", "sweml_swe", "glacier_nse")
for f in sorted(glob.glob(os.path.join(RUNS, "*", "*_evaluation", "evaluation.csv"))):
    d = pd.read_csv(f)
    if len(d) < 3: continue
    cal = [c for c in d.columns if c.startswith("cal_")]
    loss = np.column_stack([-d[c] if c[4:] in MAX else d[c] for c in cal])
    sp = np.where(np.ptp(loss, 0) > 0, np.ptp(loss, 0), 1)
    i = int(np.argmin(np.linalg.norm((loss - loss.min(0)) / sp, axis=1)))
    r = d.iloc[i]; case, name = f.split(os.sep)[-3], f.split(os.sep)[-2].replace("_evaluation", "")
    print(f"{case:26s}{name:12s}n={len(d):3d} sample {int(r['sample']):5d} " + " ".join(f"{c}={r[c]:.3f}" for c in d.columns[1:]))
