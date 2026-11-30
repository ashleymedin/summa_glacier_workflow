#!/usr/bin/env python3
"""Wolverine general stream case on trial 454 by label: stream temperature by month with the calibration and held-out RMSE,
and the lake's July-August median area by year against the imagery.

    ./score.py bed nosed
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2026-11-30", "stream_final"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2026-11-13"))
import lake_heat as lh  # noqa: E402
from infill_fit import imagery  # noqa: E402

W = os.path.join(HERE, "..", "..", "..")
lh.TRIAL = "454"
R = os.path.join(W, "runs/wolverine_general_stream/calibration_s43_rerun")
tobs = lh.obs_series(os.path.join(W, "data/domain_Wolverine/observations/calibration/USGS_15236900_daily_temperature.nc"), "t_obs")
tobs = tobs - 273.15 if tobs.max() > 200 else tobs
img = imagery(os.path.join(W, "data/domain_Wolverine/observations/lake_area"))
rms = lambda x: np.sqrt((x ** 2).mean())
for label in sys.argv[1:]:
    day, wet = lh.load(R, label, wet=(0, 2))
    e = ((day["T"] - 273.15).reindex(tobs.index) - tobs).dropna()
    cal, ev = e[e.index < "2022-10-01"], e[e.index >= "2022-10-01"]
    m = e.groupby(e.index.month).mean()
    print(f"{label:<10} RMSE {rms(cal):.2f} / {rms(ev):.2f} K  " + " ".join(f"{k}:{v:+.2f}" for k, v in m.items() if 4 <= k <= 10))
    a = wet.area[wet.area.index.month.isin([7, 8])]
    a = a.groupby(a.index.year).median() / 1e6
    print("  lake km2 model/imagery: " + " ".join(f"{y}:{a.get(y, np.nan):.3f}/{img.get(y, np.nan):.3f}" for y in range(2013, 2027)))
