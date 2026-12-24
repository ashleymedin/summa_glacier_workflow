#!/usr/bin/env python3
"""USGS glacier-wide winter balance against the stakes carried over the glacier's area by elevation (each year's line through its stakes, held flat beyond them), mm"""
import os, numpy as np, pandas as pd
W = os.path.abspath(__file__).rsplit("/scratch/", 1)[0]
for B in ("Wolverine", "Gulkana"):
    M = f"{W}/data/domain_{B}/observations/storage/mass_balance/"; s = pd.read_csv(M + f"Input_{B}_Glaciological_Data.csv"); a = pd.read_csv(M + f"Input_{B}_Area_Altitude_Distribution.csv").set_index("Year"); o = pd.read_csv(M + f"Output_{B}_Glacier_Wide_solutions_calibrated.csv").set_index("Year"); r = []
    for y in range(1990, 2026):
        q = s[(s.Year == y) & s.bw.notna()].sort_values("elevation")
        if len(q) < 3 or y not in o.index: continue
        A = a.loc[min(a.index, key=lambda k: abs(k - y))]; e = A.index.astype(float); line = np.polyfit(q.elevation, q.bw, 1)
        r.append((y, len(q), q.elevation.max(), o.Bw[y], np.average(np.interp(e, q.elevation, q.bw), weights=A), np.average(np.polyval(line, e), weights=A), o.Calibration[y]))
    r = pd.DataFrame(r, columns="year n top USGS_Bw stakes_by_area stakes_line calibration".split()).set_index("year"); r["USGS-stakes"] = r.USGS_Bw - r.stakes_by_area; print(B); print(r.round(2).to_string()); print(r.groupby("calibration").mean().round(2).to_string())
