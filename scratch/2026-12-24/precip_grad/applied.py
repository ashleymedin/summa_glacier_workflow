#!/usr/bin/env python3
"""Rain and snowfall applied, mm/yr WY2006-15, by HRU on the upland and on the glacier domains together, from label now and grad0: applied.py <case/calibration_rerun/sample_n> ..."""
import glob, sys; import netCDF4 as n, numpy as np
for r in sys.argv[1:]:
    for l in ("now", "grad0"):
        y = n.Dataset([f for f in glob.glob(f"runs/{r}_{l}/output/*_day.nc") if "spinup" not in f][0]); t = n.num2date(y["time"][:], y["time"].units); w = np.array([(a.year, a.month) >= (2005, 10) and (a.year, a.month) < (2015, 10) for a in t]); g = lambda v: np.ma.filled(y[v][w].astype(float), 0); A = g("DOMarea_mean"); A = np.where((A > 0) & (A < 1e10), A, 0); o = []
        for v in ("scalarRainfall_mean", "scalarSnowfall_mean"): x = np.where(A > 0, g(v), 0) * A; o += [(x[:, :, 0].sum(0) / A[:, :, 0].sum(0) * 86400 * 365.25).round(0).astype(int).tolist(), (x[:, :, 1:].sum((0, 2)) / A[:, :, 1:].sum((0, 2)) * 86400 * 365.25).round(0).astype(int).tolist(), round(x.sum() / A.sum() * 86400 * 365.25)]
        print(f"{r} {l:5s} rain upland {o[0]} ice {o[1]} basin {o[2]} | snow upland {o[3]} ice {o[4]} basin {o[5]}")
