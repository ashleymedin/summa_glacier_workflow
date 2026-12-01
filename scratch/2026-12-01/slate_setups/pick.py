#!/usr/bin/env python3
"""The balanced trial of a search (done trials only): on the non-dominated set, the least distance to the best of each
objective, each scaled by its span on the set, as the glacier rounds pick. Trials with a negative
discharge KGE (the first objective), which win on water temperature alone, are left out. Prints the 1-based sample and its objectives.

    pick.py slate_stream_short/mc_added
"""
import os
import sys

import netCDF4 as nc4
import numpy as np

RUNS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../runs")
run = sys.argv[1]
case = run.split("/")[0]
with nc4.Dataset(os.path.join(RUNS, run, "output", f"{case}_run0001_calibration.nc")) as d:
    o = np.ma.filled(d["objective"][:].astype(float), np.nan)
    sense = [s.strip() for s in d["objective"].sense.split(",")]
    targets = [s.strip() for s in d["objective"].target.split(",")]
loss = np.column_stack([-o[:, k] if s == "maximize" else o[:, k] for k, s in enumerate(sense)])
done = np.flatnonzero(np.isfinite(loss).all(1) & (o[:, 0] >= 0))
front = [i for i in done if not any((loss[j] <= loss[i]).all() and (loss[j] < loss[i]).any() for j in done)]
f = loss[front]
span = np.where(np.ptp(f, 0) > 0, np.ptp(f, 0), 1.0)
best = front[int(np.argmin(np.linalg.norm((f - f.min(0)) / span, axis=1)))]
print(f"{run}: {len(done)} done, {len(front)} on the front; balanced sample {best + 1}:",
      ", ".join(f"{t} {o[best, k]:.3f}" for k, t in enumerate(targets)))
for i in sorted(front, key=lambda i: loss[i, 0]):
    print(f"  {i + 1:3d}", "  ".join(f"{o[i, k]:7.3f}" for k in range(len(targets))))
