#!/usr/bin/env python3
"""Slate reruns: scores, monthly volume ratio sim/obs on gauged days, and monthly water bias, over the whole run.

    slate_months.py <rerun>:<suffix> [...]
"""
import os, sys
WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, WF)
import pandas as pd
from plot_slate_runs import aligned, kge, rmse
for spec in sys.argv[1:]:
    rerun, suf = spec.split(":")
    ev = aligned("slate_stream_org_pfwd", rerun, suf)
    q, T = ev["discharge"].dropna(), ev["stream_temperature"].dropna()
    print(f"== {spec}: volume {q.sim.sum() / q.obs.sum():.2f}")
    v = q.groupby(q.index.month).sum(); b = T.groupby(T.index.month).mean()
    print("  Q ratio", "  ".join(f"{m}:{v.sim[m] / v.obs[m]:.2f}" for m in range(5, 11)))
    print("  T bias ", "  ".join(f"{m}:{b.sim[m] - b.obs[m]:+.2f}" for m in range(5, 11) if m in b.index))
