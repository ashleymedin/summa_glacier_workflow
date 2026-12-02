#!/usr/bin/env python3
"""Half-monthly mean water temperature (C) at the gauge, observed and each slate_stream_kfix rerun's, on gauged days WY2006-Dec 2011.

    wt_cycle.py [case:]rerun:label ...
"""
import os, sys
import pandas as pd
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))
from plot_slate_runs import aligned
r = {}
for arg in sys.argv[1:]:
    p = arg.split(":"); case, run, lab = (["slate_stream_kfix"] + p) if len(p) == 2 else p
    t = aligned(case, run, lab)["stream_temperature"]["2005-10-01":"2011-12-31"]
    r["obs"] = t.obs; r[lab] = t.sim
df = pd.DataFrame(r).dropna()
df = df[df.index.month.isin(range(5, 11))]
print(df.groupby([df.index.month.rename("month"), pd.Index(df.index.day > 15, name="late")]).mean().round(1).to_string())
