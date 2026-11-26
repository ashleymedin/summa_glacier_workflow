#!/usr/bin/env python3
"""Round 10's general fronts merged with round 9's rescored on round 10's code (rescore_r9.sh): calibration scores of the round 9 members
from their c10cal reruns, held-out from <folder>_evaluation; the merged front's span-rule balanced trial and the 5 nearest, held out.

    merge_r9_r10.py
"""
import glob
import os

import netCDF4 as nc
import numpy as np
import pandas as pd

RUNS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "runs")
for case in ("wolverine_general", "gulkana_general"):
    rows = []
    for n in ("calibration", "calibration_s43"):
        e = pd.read_csv(os.path.join(RUNS, case, f"{n}_evaluation", "evaluation.csv"))
        rows += [dict(src=f"r10 {n}", sample=int(r["sample"]), k=r.cal_discharge, m=r.cal_wgms_amce, ek=r.eval_discharge, em=r.eval_wgms_amce)
                 for _, r in e.iterrows()]
    for n in ("calibration_1125r9", "calibration_s43_1125r9"):
        e = pd.read_csv(os.path.join(RUNS, case, f"{n}_evaluation", "evaluation.csv")).set_index("sample")
        for s in e.index:
            p = glob.glob(os.path.join(RUNS, case, f"{n}_rerun", f"sample_{s}_c10cal", "output", "*_calibration.nc"))
            if not p:
                continue
            with nc.Dataset(p[0]) as d:
                k, m = np.ma.filled(d["objective"][:], np.nan)[0][:2]
            rows.append(dict(src=f"r9 {n}", sample=int(s), k=k, m=m, ek=e.loc[s, "eval_discharge"], em=e.loc[s, "eval_wgms_amce"]))
    df = pd.DataFrame(rows)
    k, m = df.k.to_numpy(), df.m.to_numpy()
    df = df.iloc[[i for i in range(len(k)) if not np.any((k >= k[i]) & (m <= m[i]) & ((k > k[i]) | (m < m[i])))]].reset_index(drop=True)
    k, m = df.k.to_numpy(), df.m.to_numpy()
    sp = lambda x: (x.max() - x.min()) or 1.0  # noqa: E731
    df["d"] = np.hypot((k.max() - k) / sp(k), (m - m.min()) / sp(m))
    df = df.sort_values("d")
    print(f"\n{case}: merged front of {len(df)} ({(df.src.str[:2] == 'r9').sum()} from round 9); nearest the balance point first")
    print(df.head(8).round(3).to_string(index=False))
