"""Applied precipitation, snow share, peak upland SWE and glacier balance of each pair's balanced-trial rerun (rerun.sh), WY2006-21 means."""
import glob, sys
import numpy as np, pandas as pd, xarray as xr
R = '/Users/amedin/Research/SummaSundials/summa_glacier_workflow/runs'


def applied(d):
    """Basin-mean rain + snow after the multipliers (mm/yr), snow share, and the upland's mean yearly peak SWE (mm, area-weighted)."""
    c = d.split('/')[0]; ds = xr.open_dataset(glob.glob(f'{R}/{d}/output/{c}_rank*_sample*_day.nc')[0]).sel(time=slice('2005-10-01', '2021-09-30'))
    ok = (ds.DOMarea_mean > 0) & (ds.DOMarea_mean < 1e9); a = ds.DOMarea_mean.where(ok).fillna(0)
    good = lambda v: v.where(ok & (v >= 0) & (v < 1)).fillna(0)
    rain, snow = good(ds.scalarRainfall_mean), good(ds.scalarSnowfall_mean)
    ab = float(xr.open_dataset(f'{R}/{c}/summa_inputs/attributes.nc').HRUarea.sum())
    yrs = (ds.time[-1] - ds.time[0]).values / np.timedelta64(1, 'D') / 365.25
    dims = [x for x in rain.dims if x != 'time']
    P = float(((rain + snow) * a).sum(dims).sum()) * 86400 / ab / yrs
    S = float((snow * a).sum(dims).sum()) * 86400 / ab / yrs
    up = ds.scalarSWE_mean.isel(dom=0).where(ok.isel(dom=0)) if 'dom' in ds.scalarSWE_mean.dims else ds.scalarSWE_mean
    w = a.isel(dom=0) if 'dom' in a.dims else a
    swe = (up.fillna(0) * w).sum([x for x in up.dims if x != 'time']) / w.sum([x for x in w.dims if x != 'time'])
    wy = swe.time.dt.year + (swe.time.dt.month >= 10)
    mb = float(ds.basin__GlacierMassChange_mean.mean()) * 86400 * 365.25 / 1000
    return P, S / P, float(swe.groupby(wy).max().mean()), mb


for d in sys.argv[1:]:
    P, f, swe, mb = applied(d)
    print(f'{d:58s} P {P:6.0f} mm/yr  snow {100 * f:4.0f}%  upland peak SWE {swe:6.0f} mm  glacier balance {mb:6.2f} m w.e./yr')
