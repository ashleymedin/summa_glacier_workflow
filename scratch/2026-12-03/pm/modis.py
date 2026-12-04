"""Gulkana HRU 1 snow cover, WY2006-12: MODIS fSCA against each rerun's (clean ice counted as snow, other domains snow-covered above 10 mm SWE)."""
import glob, sys
import numpy as np, pandas as pd, xarray as xr
R = '/Users/amedin/Research/SummaSundials/summa_glacier_workflow'
obs = xr.open_dataset(f'{R}/scratch/2026-12-03/gulkana_warm/hru1_modis_sca.nc').sca_obs.to_series()
obs.index = obs.index.normalize() - pd.Timedelta(days=1)


def model(d):
    """Daily HRU 1 fSCA and upland SWE (mm)."""
    c = d.split('/')[0]; ds = xr.open_dataset(glob.glob(f'{R}/runs/{d}/output/{c}_rank*_sample*_day.nc')[0]).isel(hru=0).sel(time=slice('2005-10-01', '2012-09-30'))
    a = ds.DOMarea_mean.where(ds.DOMarea_mean > 0, 0)
    cov = (ds.scalarSWE_mean > 10).astype(float); cov[dict(dom=1)] = 1.0
    f = ((cov * a).sum('dom') / a.sum('dom')).to_series(); f.index = f.index.normalize()
    s = ds.scalarSWE_mean.isel(dom=0).to_series(); s.index = s.index.normalize()
    return f, s


def half(x, y):
    """First day from April the series falls under halfway between 1 and its summer floor (July-August minimum)."""
    s = x[f'{y}-04-01':f'{y}-09-30'].dropna(); fl = s[f'{y}-07-01':f'{y}-08-31'].min()
    b = s[s < (1 + fl) / 2]
    return b.index[0].strftime('%m-%d') if len(b) else '  -  '


runs = sys.argv[1:]
M = {d: model(d) for d in runs}
print('June-mean fSCA and half-cover date by water year (MODIS, then each run); upland peak SWE (mm)')
for y in range(2006, 2013):
    line = f'{y}  MODIS {obs[f"{y}-06-01":f"{y}-06-30"].mean():.2f} {half(obs, y)}'
    for d, (f, s) in M.items():
        line += f'  | {f[f"{y}-06-01":f"{y}-06-30"].mean():.2f} {half(f, y)} {s[f"{y - 1}-10-01":f"{y}-09-30"].max():5.0f}'
    print(line)
print('runs: ' + '  |  '.join(runs))
