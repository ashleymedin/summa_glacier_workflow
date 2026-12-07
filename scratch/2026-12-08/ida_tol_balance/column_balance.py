"""Energy and water balance residuals per domain on a column basis (W m-2), for several runs.

usage: python column_balance.py <dir holding one folder per run> run1 run2 ...
Domain residuals are depth-weighted means (W m-3, kg m-3 s-1), so times domain depth gives per area.
Water is also shown as its latent-heat equivalent (x Lf) to compare with energy.
"""
import sys, glob
import numpy as np
import xarray as xr

LF = 3.34e5  # latent heat of fusion (J kg-1)

def clean(x):
    return x.where((x != -9999.) & (abs(x) < 1e10))

def depths(d):
    """Snow, soil and glacier-ice depth (m) per time and HRU from mLayerDepth."""
    z = d.mLayerDepth.where(d.mLayerDepth > -9998)
    nSn, nSo, nGl = d.nSnow, d.nSoil, d.nGlce
    k = xr.DataArray(np.arange(z.sizes['midToto']), dims='midToto')
    snow = z.where(k < nSn).sum('midToto')
    soil = z.where((k >= nSn) & (k < nSn + nSo)).sum('midToto')
    glce = z.where((k >= nSn + nSo) & (k < nSn + nSo + nGl)).sum('midToto')
    return snow, soil, glce

rows = []
for run in sys.argv[2:]:
    d = xr.open_dataset(glob.glob(f'{sys.argv[1]}/{run}/*timestep*.nc')[0])
    dt = float((d.time[1] - d.time[0]) / np.timedelta64(1, 's'))
    snow, soil, glce = depths(d)
    can = d.scalarCanopyDepth.where(d.scalarCanopyDepth > 0)
    col = {
        'cas nrg': clean(d.balanceCasNrg) * can, 'veg nrg': clean(d.balanceVegNrg) * can,
        'snow nrg': clean(d.balanceSnowNrg) * snow, 'soil nrg': clean(d.balanceSoilNrg) * soil,
        'glce nrg': clean(d.balanceGlceNrg) * glce,
        'veg wat': clean(d.balanceVegMass) * can * LF, 'snow wat': clean(d.balanceSnowMass) * snow * LF,
        'soil wat': clean(d.balanceSoilMass) * soil * LF, 'glce wat': clean(d.balanceGlceMass) * glce * LF,
        'aq wat': clean(d.balanceAqMass) * LF,
    }
    steps = int(d.numSteps.where(d.numSteps >= 0).sum())
    wall = float(d.wallClockTime.where(d.wallClockTime >= 0).sum())
    print(f'== {run}: {steps} solver steps, {wall:.1f} s')
    print(f'   {"domain":9s} {"mean|x| W m-2":>14s} {"p99 W m-2":>10s} {"worst HRU cum MJ m-2":>21s}')
    for k, x in col.items():
        a = abs(x).values; a = a[np.isfinite(a)]
        if a.size == 0:
            continue
        cum = (x.fillna(0).sum('time') * dt / 1e6).values.ravel()
        i = np.argmax(abs(cum))
        print(f'   {k:9s} {a.mean():14.3g} {np.percentile(a, 99):10.3g} {cum[i]:21.3f}')
