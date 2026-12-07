#!/usr/bin/env python3
"""Monthly water-temperature bias (sim - gauge) on the gauge's days of stream-case reruns.

    temp_bias.py <basin> <case>:<rerun>:<suffix> [...]
"""
import os, sys
WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, WF)
import pandas as pd
from plot_setup_runs import OBS, TEMP, reach_temperature, series
basin = sys.argv[1]
to = series(os.path.join(WF, OBS[basin][0], TEMP[basin]), "t_obs").dropna()
to = (to - 273.15 if to.max() > 200 else to).resample("D").mean().dropna()
for spec in sys.argv[2:]:
    case, rerun, suf = spec.split(":")
    e = (reach_temperature(case, rerun, suf).reindex(to.index) - to).dropna()
    b = e.groupby(e.index.month).mean()
    print(f"{suf:>10}", "  ".join(f"{m}:{b[m]:+.2f}" for m in b.index))
