"""Per-run summary for gulkana_wolverine: IDA steps, wall time, soil/snow energy residuals.

usage: python summary.py <runs dir>/gulkana_wolverine run1 run2 ...
Cumulative residual (MJ m-3) is for the worst soil HRU; freezing = steps where soil ice changes.
"""
import sys, glob
import numpy as np
import xarray as xr

def clean(x):
    return x.where((x != -9999.) & (abs(x) < 1e20))

print(f'{"run":8s} {"steps":>9s} {"wall s":>7s} {"soil mean|x|":>12s} {"soil p99":>9s} {"soil max":>9s} {"snow mean|x|":>12s} {"soil cum MJ m-3":>15s} {"of it freezing":>14s}')
for run in sys.argv[2:]:
    d = xr.open_dataset(glob.glob(f'{sys.argv[1]}/{run}/*timestep*.nc')[0])
    soil, snow = clean(d.balanceSoilNrg), clean(d.balanceSnowNrg)
    ice = d.scalarTotalSoilIce
    frz = (abs(ice.diff('time')) > 1e-6).reindex_like(ice, fill_value=False)
    cum = (soil.fillna(0).sum('time') * 3600 / 1e6).values.ravel()
    cfz = (soil.where(frz).fillna(0).sum('time') * 3600 / 1e6).values.ravel()
    i = np.argmax(abs(cum))
    a = abs(soil).values; a = a[np.isfinite(a)]
    print(f'{run:8s} {int(d.numSteps.where(d.numSteps >= 0).sum()):9d} {float(d.wallClockTime.where(d.wallClockTime >= 0).sum()):7.1f} '
          f'{a.mean():12.3g} {np.percentile(a, 99):9.3g} {a.max():9.3g} {float(abs(snow).mean()):12.3g} {cum[i]:15.3f} {cfz[i]:14.3f}')
