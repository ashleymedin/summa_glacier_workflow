#!/usr/bin/env python3
"""Top-band upland of calibration-years reruns: snowfall, least snow by year and its growth: growth.py <case/round_rerun/sample_label> ..."""
import glob, sys, netCDF4 as n, numpy as np, pandas as pd
for r in sys.argv[1:]:
    y = n.Dataset([x for x in glob.glob(f"runs/{r}/output/*_day.nc") if "spinup" not in x][0]); t = pd.to_datetime(n.num2date(y["time"][:], y["time"].units, only_use_cftime_datetimes=False)); wy = t.year + (t.month >= 10)
    s, p = (pd.Series(np.ma.filled(y[k][:, 2, 0].astype(float), np.nan), index=t)["2005-10":"2015-09"] for k in ("scalarSWE_mean", "scalarSnowfall_mean")); w = s.index.year + (s.index.month >= 10); m = s.groupby(w).min(); q = p.groupby(w).sum().mean() * 86400
    print(f"{r.split('/')[-1]:28s} snowfall {q:.0f} mm/yr, growth {100 * np.polyfit(m.index, m, 1)[0] / q:.0f}%, least snow by year {m.round(0).astype(int).tolist()}")
