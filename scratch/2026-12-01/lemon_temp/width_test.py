#!/usr/bin/env python3
"""Offline test of a wetted width for Lemon Creek's gauge reach: the heat it gains over its inflows' mix scaled by (Q/Qmean)^b,
capped at 1, the friction heat (g dz / c_p over the fall) left as it is. Half-month means from March to July over the gauge's years.

    python scratch/2026-12-01/lemon_temp/width_test.py RUN_OUTPUT FALL_M
"""
import subprocess
import sys

import numpy as np
import pandas as pd

sys.argv += [] 
out, fall = sys.argv[1], float(sys.argv[2])
exec(open(__file__.replace("width_test.py", "spring.py")).read().split("df = df[(df.index")[0])  # spring.py's daily frame
fric = 9.81 * fall / 4186.0
q, t, mix = df["Qseg3"], df["Tseg3"], df["mix at gauge"]
qbar = q[q.index >= "2006-10-01"].mean()
gain = t - mix - fric
res = {"obs T": df["obs T"], "model": t, "mix": mix}
for b in (0.26, 0.5):
    f = np.minimum((q / qbar) ** b, 1.0)
    res[f"b={b}"] = mix + fric + gain * f
r = pd.DataFrame(res)
r = r[(r.index >= "2018-01-01") & r.index.month.isin([3, 4, 5, 6, 7, 8, 9, 10])]
key = r.index.month.astype(str).str.zfill(2) + np.where(r.index.day <= 15, "a", "b")
print(f"Qmean {qbar:.2f} m3/s, friction {fric:.2f} K")
print(r.groupby(key).mean().round(2).T.to_string())
