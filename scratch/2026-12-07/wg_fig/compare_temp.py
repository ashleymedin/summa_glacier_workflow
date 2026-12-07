#!/usr/bin/env python3
"""Monthly mean reach temperature at the gauge, 2016-2026, of stream-case reruns: compare_temp.py <case> <rerun>:<suffix> [...]"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.."))
import pandas as pd
from plot_setup_runs import reach_temperature
case = sys.argv[1]
rows = {}
for spec in sys.argv[2:]:
    rerun, suffix = spec.split(":")
    t = reach_temperature(case, rerun, suffix)
    rows[spec] = t[(t.index >= "2006-10-01")].groupby(t.index[(t.index >= "2006-10-01")].month).mean()
print(pd.DataFrame(rows).round(2).to_string())
