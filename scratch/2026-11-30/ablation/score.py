#!/usr/bin/env python3
"""Trial 420 with and without the bedrock (run.sh), with stream_final's lake ladder: water-temperature RMSE over the calibration and
evaluation years and the mean error by month, scored as stream_final/lake_heat.py scores them."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "stream_final"))
import numpy as np  # noqa: E402
import lake_heat as lh  # noqa: E402

W = os.path.join(HERE, "..", "..", "..")
R = os.path.join(W, "runs/wolverine_stream_delta/calibration_final_rerun")
lh.TRIAL = "420"
tobs = lh.obs_series(os.path.join(W, "data/domain_Wolverine/observations/calibration/USGS_15236900_daily_temperature.nc"), "t_obs")
tobs = tobs - 273.15 if tobs.max() > 200 else tobs
for label in sys.argv[1:] or ["nolake", "nolake_none", "lake", "fetch", "fetch_none"]:
    day, _ = lh.load(R, label)
    e = ((day["T"] - 273.15).reindex(tobs.index) - tobs).dropna()
    rm = lambda p: np.sqrt((e[p[0]:p[1]] ** 2).mean())
    m = e.groupby(e.index.month).mean().reindex([4] + lh.MONTHS)
    print(f"{label:12s} RMSE {rm(lh.CAL):.2f} / {rm(lh.EVAL):.2f} K  " + " ".join(f"{k}:{v:+.2f}" for k, v in m.items()))
