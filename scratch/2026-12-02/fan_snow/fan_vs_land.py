#!/usr/bin/env python3
"""A Gulkana stream run's fan against its HRU's upland: peak SWE, melt-out, snowfall and June fan water temperature by year.
    fan_vs_land.py RUN [HRU_INDEX] [FAN_DOM]"""
import sys
import netCDF4 as nc, numpy as np, pandas as pd, glob
run = sys.argv[1]; h = int(sys.argv[2]) if len(sys.argv) > 2 else 0
d = nc.Dataset(sorted(glob.glob(f"{run}/output/*sample*_day.nc"))[-1])
t = pd.to_datetime(nc.num2date(d['time'][:], d['time'].units).astype(str), format="mixed").round("D")
types = np.ma.filled(d['domType'][:], -1)
k = int(sys.argv[3]) if len(sys.argv) > 3 else int(np.nonzero(types[h] == 5)[0][0])
s = lambda v, kk: pd.Series(np.asarray(d[v][:, h, kk], float), t) if v in d.variables else None
up, fan = s('scalarSWE_mean', 0), s('scalarSWE_mean', k)
sfu, sff = s('scalarSnowfall_mean', 0), s('scalarSnowfall_mean', k)
T = s('scalarStreamTemp_mean', k)
mo = lambda x: x[x < 1].index[0].strftime('%m-%d') if (x < 1).any() else '-'
print(f"elev up {float(d['DOMelev_mean'][0, h, 0]):.0f} fan {float(d['DOMelev_mean'][0, h, k]):.0f}")
for y in range(t[0].year + 1, t[-1].year + 1):
    a, b = up[f'{y}-02-01':f'{y}-08-31'], fan[f'{y}-02-01':f'{y}-08-31']
    print(y, f"peak up {a.max():5.0f} fan {b.max():5.0f}  out up {mo(a[a.index > a.idxmax()])} fan {mo(b[b.index > b.idxmax()])}"
          f"  snowfall up {sfu[f'{y-1}-10-01':f'{y}-09-30'].sum() * 86400:5.0f} fan {sff[f'{y-1}-10-01':f'{y}-09-30'].sum() * 86400:5.0f}"
          + (f"  fan T Jun {T[f'{y}-06'].mean() - (273.15 if T.max() > 200 else 0):.2f}" if T is not None else ""))
