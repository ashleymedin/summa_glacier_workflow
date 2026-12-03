"""Lower Slate outlet temperature against the gauge, by month: bias and RMSE (C) for several reruns of trial 113."""
import sys, numpy as np, pandas as pd, xarray as xr
R = '/Users/amedin/Research/SummaSundials/summa_glacier_workflow/runs/slate_stream_org_ir/mc_org_ir_rerun'
o = xr.open_dataset('/Users/amedin/Research/SummaSundials/summa_glacier_workflow/data/domain_SlateCreek/observations/calibration/USGS_15564879_daily_temperature.nc')
obs = o.t_obs.squeeze().to_series()
obs.index = (obs.index - pd.Timedelta("1D")).normalize()  # stamped at the end of the day
rows = {}
for lab in sys.argv[1:]:
    ds = xr.open_dataset(f'{R}/sample_113_{lab}/output/slate_stream_org_ir_rank0001_sample000001_day.nc')
    t = ds.scalarStreamTemp_mean.isel(hru=11, dom=1).to_series() - 273.15
    t.index = t.index.normalize()
    e = (t - obs).dropna()
    e = e[e.index >= '2006-10-01']
    g = e.groupby(e.index.month)
    rows[(lab, 'bias')] = g.mean(); rows[(lab, 'rmse')] = np.sqrt((e**2).groupby(e.index.month).mean())
    rows[(lab, 'n')] = g.size()
    print(f'{lab}: all-days RMSE {np.sqrt((e**2).mean()):.3f}, n {len(e)}')
print(pd.DataFrame(rows).round(2).to_string())
