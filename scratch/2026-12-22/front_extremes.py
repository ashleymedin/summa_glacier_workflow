#!/usr/bin/env python3
"""Best value of each objective over all trials of the two 16t seeds, the scores of the best-discharge trial, and the best discharge by quarter of the search.

    front_extremes.py
"""
import glob, os
import netCDF4 as nc4, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../runs")
for c in ["wolverine_general_stream", "wolverine_stream_delta", "gulkana_general_stream", "gulkana_stream", "lemon_general_stream", "lemon_stream_grus", "slate_general_stream", "slate_added_stream"]:
    for n in ["onestage", "onestage_s43"]:
        with nc4.Dataset(glob.glob(f"{R}/{c}/{n}/output/*_calibration.nc")[0]) as d:
            o = np.ma.filled(d["objective"][:].astype(float), np.nan); t = d["objective"].target
        q = o[:, 0]; i = int(np.nanargmax(q))
        print(f"{c:26s}{n:13s} {t}: best NSE trial {i+1} {np.round(o[i], 2)} | min others {np.round(np.nanmin(o[:, 1:], 0), 2)} | best NSE by quarter {[round(float(np.nanmax(x)), 2) for x in np.array_split(q, 4)]} failed {int(np.isnan(q).sum())}/{len(q)}")
