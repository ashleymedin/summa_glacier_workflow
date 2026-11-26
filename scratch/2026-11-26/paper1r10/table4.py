#!/usr/bin/env python3
"""Calibrated values of the balanced trials for glacier.tex Table 4: each searched parameter, its value and where it sits in its
search range (0-1, in the search's own transform); * marks within 3% of a limit, the table's red.

    table4.py wolverine_general:calibration_s43:454 gulkana_general:calibration_s43:465 ...
"""
import glob
import os
import sys

import netCDF4 as nc4
import numpy as np

RUNS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "runs")
rows = {}
for arg in sys.argv[1:]:
    case, name, s = arg.split(":")
    with nc4.Dataset(sorted(glob.glob(os.path.join(RUNS, case, name, "output", "*_calibration.nc")))[0]) as d:
        i = int(np.flatnonzero(d["sample"][:] == int(s))[0]) if "sample" in d.variables else int(s) - 1
        for v in d.variables.values():
            if getattr(v, "sampled", 0) != 1 or v.dimensions[:1] != ("sample",):
                continue
            x = np.ravel(v[i])
            lo, hi = v.lower_bound, v.upper_bound
            f = (lambda y: np.log10(y)) if v.transformation == "log" else (lambda y: y)
            pos = (f(x) - f(lo)) / (f(hi) - f(lo))
            cell = ", ".join(f"{a:.3g}{'*' if min(p, 1 - p) < 0.03 else ''}" for a, p in zip(x, pos))
            rows.setdefault(v.name, {})[arg] = cell
w = max(map(len, rows))
print(" " * w, *[a.split(":")[0] for a in sys.argv[1:]], sep=" | ")
for k, r in rows.items():
    print(k.ljust(w), *[r.get(a, "-") for a in sys.argv[1:]], sep=" | ")
