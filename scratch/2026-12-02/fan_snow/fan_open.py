#!/usr/bin/env python3
"""The day each spring the fan opens, model against Sentinel-2: the model's first of five days running with under 5 mm SWE
and under 1 cm of ice on the fan; Sentinel-2's bracket, the last clear scene with over half the box snow or ice and the first
under a fifth (acquire_lake_area.py's snow fraction over the fan; clear = under 0.3 cloud).
    fan_open.py S2_CSV RUN[:label] ..."""
import glob
import sys

import netCDF4 as nc
import numpy as np
import pandas as pd

s2 = pd.read_csv(sys.argv[1], parse_dates=["date"])
s2 = s2[s2.bad < 0.3]
rows = {}
for spec in sys.argv[2:]:
    run, _, lab = spec.partition(":")
    d = nc.Dataset([f for f in glob.glob(f"{run}/output/*sample*_day.nc")][0])
    t = pd.to_datetime(nc.num2date(d["time"][:], d["time"].units).astype(str), format="mixed").round("D")
    types = np.ma.filled(d["domType"][:], -1)
    h, k = (int(i[0]) for i in np.nonzero(types == 5))
    swe = pd.Series(np.asarray(d["scalarSWE_mean"][:, h, k], float), t)
    ice = pd.Series(np.asarray(d["scalarLakeIceThick_mean"][:, h, k], float), t) if "scalarLakeIceThick_mean" in d.variables else swe * 0
    out = {}
    for y in range(t[0].year + 1, t[-1].year + 1):
        o = ~((swe > 5) | (ice > 0.01))[f"{y}-03-01":f"{y}-09-30"]
        run5 = o.astype(int).rolling(5).sum().shift(-4) == 5  # the first of five open days
        out[y] = run5[run5].index[0].strftime("%m-%d") if run5.any() else "shut"
    rows[lab or run] = out
obs = {}
for y in range(2016, 2027):
    a = s2[s2.date.dt.year == y].sort_values("date")
    snowy, clear = a[a.snow > 0.5], a[a.snow < 0.2]
    if len(snowy):
        after = clear[clear.date > snowy.date.iloc[-1]]
        obs[y] = f"{snowy.date.iloc[-1]:%m-%d}..{after.date.iloc[0]:%m-%d}" if len(after) else f"after {snowy.date.iloc[-1]:%m-%d}"
df = pd.DataFrame(rows)
df.insert(0, "S2", pd.Series(obs))
print(df.to_string())
