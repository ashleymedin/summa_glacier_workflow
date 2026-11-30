#!/usr/bin/env python3
"""Stream-temperature scores of reruns by label: Gulkana's fan (trial 440) over its winter (to 20 May), July-August and whole
record, and Wolverine (trial 420) by month with the calibration and held-out RMSE, as stream_final/lake_heat.py reads them.

    ./score.py gulkana fan fan_airTempGW ...      ./score.py wolverine fetch fetch_mix ...
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "stream_final"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import lake_heat as lh  # noqa: E402

W = os.path.join(HERE, "..", "..", "..")
basin, labels = sys.argv[1], sys.argv[2:]
case, trial, site, dom = {"gulkana": ("gulkana_stream", "440", "15478040", "Gulkana"),
                          "wolverine": ("wolverine_stream_delta", "420", "15236900", "Wolverine")}[basin]
lh.TRIAL = trial
R = os.path.join(W, f"runs/{case}/calibration_final_rerun")
tobs = lh.obs_series(os.path.join(W, f"data/domain_{dom}/observations/calibration/USGS_{site}_daily_temperature.nc"), "t_obs")
tobs = tobs - 273.15 if tobs.max() > 200 else tobs
rms = lambda x: np.sqrt((x ** 2).mean())
for label in labels:
    day, _ = lh.load(R, label, wet=(0, 0))
    e = ((day["T"] - 273.15).reindex(tobs.index) - tobs).dropna()
    if basin == "gulkana":
        winter = e[(e.index.month <= 4) | ((e.index.month == 5) & (e.index.day <= 20)) | (e.index.month >= 11)]
        jja = e[e.index.month.isin([7, 8])]
        print(f"{label:22s} winter {winter.mean():+.2f} / {rms(winter):.2f}  Jul-Aug {rms(jja):.2f}  all {rms(e):.2f} K  (n {len(winter)}, {len(jja)}, {len(e)})")
    else:
        m = e.groupby(e.index.month).mean().reindex([4, 5, 6, 7, 8, 9, 10])
        print(f"{label:22s} RMSE {rms(e[lh.CAL[0]:lh.CAL[1]]):.2f} / {rms(e[lh.EVAL[0]:lh.EVAL[1]]):.2f} K  " + " ".join(f"{k}:{v:+.2f}" for k, v in m.items()))
