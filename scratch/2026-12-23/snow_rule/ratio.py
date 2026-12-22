#!/usr/bin/env python3
"""One snow rule for every setup, tried on the reruns there are: how fast the snow left at each year's least grows on each upland band, against that band's snowfall, over the calibration years (WY2006-15) and the whole record: ratio.py"""
import glob, re, sys
import netCDF4 as n, numpy as np, pandas as pd
P = sorted(glob.glob("runs/*/calibration_r16*_rerun/sample_*/output/*_day.nc") + glob.glob("runs/*/calibration_r15_noflow_rerun/sample_*/output/*_day.nc") + glob.glob("runs/*/onestage*_rerun/sample_*/output/*_day.nc")); P = [f for f in P if not sys.argv[1:] or f.split("/output")[0].endswith(sys.argv[1])]; seen = set()
for f in P:
    if "spinup" in f or "_cal/" in f: continue
    r = f[5:].split("/output")[0]; key = re.sub(r"_(aligned|heat|main|rough|width|ice|frozen|r16t)$", "", r)
    if key in seen: continue
    try:
        y = n.Dataset(f); t = pd.to_datetime(n.num2date(y["time"][:], y["time"].units, only_use_cftime_datetimes=False)); A = np.ma.filled(y["DOMarea_mean"][-1, :, 0].astype(float), 0); g = lambda k: pd.DataFrame(np.ma.filled(y[k][:, :, 0].astype(float), np.nan), index=t).loc[:, A > 1e4]
        s, p = g("scalarSWE_mean"), g("scalarSnowfall_mean") * 86400
    except Exception as e: continue
    if t[-1].year < 2016: continue
    seen.add(key); o = []
    for a, b in (("2005-10", "2015-09"), ("2005-10", "2026-09")):
        m = s[a:b].groupby(lambda i: i.year + (i.month >= 10)).min(); q = p[a:b].groupby(lambda i: i.year + (i.month >= 10)).sum().mean(); gr = pd.Series({k: np.polyfit(m.index, m[k], 1)[0] for k in m}); k = (gr / q).idxmax(); o += [f"{gr[k]:6.0f} mm/yr {100 * gr[k] / q[k]:5.1f}%  bare in {int((m[k] < 20).sum())}/{len(m)} yr"]
    print(f"{key:62s} cal: {o[0]} | all: {o[1]}")
