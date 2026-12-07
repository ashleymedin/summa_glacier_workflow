"""Compare IDA energy-balance residuals, old vs new layer-energy tolerance.

usage: python compare_balance.py <runs dir>
Freezing window = output steps where soil ice changes. Balances are W m-3, step-averaged.
"""
import sys, glob
import numpy as np
import xarray as xr

VARS = ['balanceSoilNrg', 'balanceSnowNrg', 'balanceGlceNrg', 'balanceVegNrg', 'balanceCasNrg', 'balanceSoilMass']

def load(d):
    return xr.open_dataset(glob.glob(f'{d}/*timestep*.nc')[0])

def stats(x, mask):
    x = np.where((x == -9999.) | (np.abs(x) > 1e20), np.nan, x)[mask]
    x = x[np.isfinite(x)]
    if x.size == 0:
        return '      --'
    return f'{np.mean(np.abs(x)):9.3g} {np.max(np.abs(x)):9.3g}'

for case in ['mizoguchi1990', 'gulkana_wolverine']:
    old, new = load(f'{sys.argv[1]}/{case}/old'), load(f'{sys.argv[1]}/{case}/new')
    ice = old['scalarTotalSoilIce'].values
    frz = np.zeros_like(ice, dtype=bool)
    frz[1:] = np.abs(np.diff(ice, axis=0)) > 1e-6
    print(f'== {case}: {frz.sum()} of {frz.size} HRU-steps change soil ice')
    print(f'   IDA steps old {int(old.numSteps.where(old.numSteps >= 0).sum())}  new {int(new.numSteps.where(new.numSteps >= 0).sum())}')
    print(f'   wall clock old {float(old.wallClockTime.where(old.wallClockTime >= 0).sum()):.1f} s  new {float(new.wallClockTime.where(new.wallClockTime >= 0).sum()):.1f} s')
    print(f'   {"variable":16s} {"window":8s}   old mean|x|  max|x|   new mean|x|  max|x|')
    for v in VARS:
        if v not in old:
            continue
        for name, m in [('freezing', frz), ('all', np.ones_like(frz))]:
            print(f'   {v:16s} {name:8s} {stats(old[v].values, m)}   {stats(new[v].values, m)}')
        o, n = old[v].values, new[v].values
        ok = np.isfinite(o) & np.isfinite(n) & (o != -9999.) & (n != -9999.) & (np.abs(o) < 1e20) & frz
        if ok.any():
            print(f'   {"":16s} p99 |x| freezing: old {np.percentile(np.abs(o[ok]), 99):.3g}  new {np.percentile(np.abs(n[ok]), 99):.3g}')
