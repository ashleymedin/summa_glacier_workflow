#!/usr/bin/env python3
"""Snow left at each year's least on every HRU's upland, and its growth over the run, for the pick's check: tower.py <run folder> ..."""
import glob, sys
import netCDF4 as n, numpy as np, pandas as pd
for r in sys.argv[1:]:
    y = n.Dataset([x for x in glob.glob(f"runs/{r}/output/*_day.nc") if "spinup" not in x][0]); t = pd.to_datetime(n.num2date(y["time"][:], y["time"].units, only_use_cftime_datetimes=False)); A = np.ma.filled(y["DOMarea_mean"][-1, :, 0].astype(float), 0)
    s = pd.DataFrame(np.ma.filled(y["scalarSWE_mean"][:, :, 0].astype(float), np.nan), index=t, columns=np.ma.filled(y["hruId"][:], 0)).loc[:, A > 0]; m = s.groupby(t.year).min().iloc[1:-1]
    print(r, {int(h): f"{m[h].iloc[0]:.0f} to {m[h].iloc[-1]:.0f} mm, {np.polyfit(m.index, m[h], 1)[0]:.0f} a year" for h in m if m[h].max() > 20} or "no snow survives a summer")
