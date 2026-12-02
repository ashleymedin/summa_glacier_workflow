#!/usr/bin/env python3
"""Six-year (Oct 2005-Dec 2011) scores of Slate reruns: discharge KGE, SNOTEL SWE KGE, MODIS SCA RMSE, water T RMSE, and May KGE of discharge.

    scores.py [[case:]rerun:]label ...   (case defaults to slate_stream_short, rerun to mc_added_fc_rerun)
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))
from plot_slate_runs import aligned, kge, rmse

print(f"{'run':28s} {'Q KGE':>6s} {'May-Jun':>7s} {'SWE KGE':>7s} {'SCA':>6s} {'T RMSE':>6s}")
for arg in sys.argv[1:]:
    parts = arg.split(":")
    case, run, lab = ["slate_stream_short", "mc_added_fc_rerun"][:3 - len(parts)] + parts
    a = {k: v["2005-10-01":"2011-12-31"].dropna() for k, v in aligned(case, run, lab).items()}
    q = a["discharge"]
    mj = q[q.index.month.isin([5, 6])]
    print(f"{arg:28s} {kge(q):6.3f} {kge(mj):7.3f} {kge(a['snotel_swe']):7.3f} {rmse(a['modis_sca']):6.3f} {rmse(a['stream_temperature']):6.2f}")
