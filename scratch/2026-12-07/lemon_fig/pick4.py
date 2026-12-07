#!/usr/bin/env python3
"""Balanced trial of a merged two-seed front over all objectives, each scaled by its span on the merged front.

    pick4.py <case> <name> <name_s43>
"""
import os
import sys

import netCDF4 as nc4
import numpy as np

RUNS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../runs")
case, names = sys.argv[1], sys.argv[2:]
rows = []
for n in names:
    with nc4.Dataset(os.path.join(RUNS, case, n, "output", f"{case}_run0001_calibration.nc")) as d:
        o = np.ma.filled(d["objective"][:].astype(float), np.nan)
        sense = [s.strip() for s in d["objective"].sense.split(",")]
        targets = [s.strip() for s in d["objective"].target.split(",")]
    rows += [(n, i + 1, o[i]) for i in range(len(o)) if np.isfinite(o[i]).all()]
o = np.array([r[2] for r in rows])
loss = np.column_stack([-o[:, k] if s == "maximize" else o[:, k] for k, s in enumerate(sense)])
front = [i for i in range(len(rows)) if not any((loss[j] <= loss[i]).all() and (loss[j] < loss[i]).any() for j in range(len(rows)))]
f = loss[front]
span = np.where(np.ptp(f, 0) > 0, np.ptp(f, 0), 1.0)
best = front[int(np.argmin(np.linalg.norm((f - f.min(0)) / span, axis=1)))]
print(f"{case}: {len(rows)} done, {len(front)} on the merged front; targets {', '.join(targets)}")
print(f"balanced {rows[best][0]}:{rows[best][1]}", "  ".join(f"{v:.3f}" for v in rows[best][2]))
for i in sorted(front, key=lambda i: loss[i, 0])[:12]:
    print(f"  {rows[i][0]:>22}:{rows[i][1]:<4}", "  ".join(f"{v:8.3f}" for v in rows[i][2]))
