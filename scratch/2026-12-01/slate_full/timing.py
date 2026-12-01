#!/usr/bin/env python3
"""Discharge timing of Slate reruns against the gauge: each year's spring peak date and flow, and the mean flow of each month May-Oct.

    timing.py mc_added_rerun:35 mc_added_full_rerun:136 ...
"""
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))
from plot_slate_runs import aligned

runs = [x.split(":") for x in sys.argv[1:]]
q = {f"{r}:{s}": aligned("slate_stream_short", r, s)["discharge"]["2005-10-01":"2011-12-31"] for r, s in runs}
obs = next(iter(q.values())).obs
series = {"gauge": obs, **{k: v.sim for k, v in q.items()}}
print("spring peak (Apr-Jun) date, m3/s")
for y in range(2006, 2012):
    row = []
    for k, s in series.items():
        w = s[f"{y}-04-01":f"{y}-06-30"].dropna()
        row.append(f"{w.idxmax():%m-%d} {w.max():5.1f}")
    print(y, " | ".join(row))
print("\nmean flow by month (m3/s), all years:", " | ".join(series))
for m in range(5, 11):
    print(f"{m:2d}", "  ".join(f"{s[s.index.month == m].mean():6.2f}" for s in series.values()))
print("\nAug-Oct days the flow rises >50% day to day (rain peaks), gauge vs runs:",
      [int(((s.pct_change() > 0.5) & s.index.month.isin([8, 9, 10])).sum()) for s in series.values()])
