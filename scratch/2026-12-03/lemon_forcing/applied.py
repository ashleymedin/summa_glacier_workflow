"""Precipitation SUMMA applied (rain + snow after its multipliers, DOM-area weighted) in each paper trial's rerun, WY2006-21 basin mean, mm/yr."""
import xarray as xr, numpy as np
R = '/Users/amedin/Research/SummaSundials/summa_glacier_workflow/runs'
T = {'Wolverine added 420': 'wolverine_added_10b/calibration_s43_rerun/sample_420', 'Wolverine general 454': 'wolverine_general/calibration_s43_rerun/sample_454',
     'Gulkana added 440': 'gulkana_added_10b/calibration_rerun/sample_440', 'Gulkana general 465': 'gulkana_general/calibration_s43_rerun/sample_465',
     'Lemon added 458': 'lemon_grus_snow/calibration_rerun/sample_458', 'Lemon general cheap 6': 'lemon_general_grus/cheap_adv_rerun/sample_6'}
for k, d in T.items():
    c = d.split('/')[0]; ds = xr.open_dataset(f'{R}/{d}/output/{c}_rank0001_sample000001_day.nc').sel(time=slice('2005-10-01', '2021-09-30'))
    ok = (ds.DOMarea_mean > 0) & (ds.DOMarea_mean < 1e9); a = ds.DOMarea_mean.where(ok); ds["scalarSnowfall_mean"] = ds.scalarSnowfall_mean.where(ok & (ds.scalarSnowfall_mean >= 0) & (ds.scalarSnowfall_mean < 1)); p = (ds.scalarRainfall_mean.where(ok & (ds.scalarRainfall_mean >= 0) & (ds.scalarRainfall_mean < 1)).fillna(0) + ds.scalarSnowfall_mean.fillna(0))
    ab = float(xr.open_dataset(f'{R}/{c}/summa_inputs/attributes.nc').HRUarea.sum())
    tot = float((p * a.fillna(0)).sum([x for x in p.dims if x != 'time']).sum() * 86400 / ab)
    yrs = (ds.time[-1] - ds.time[0]).values / np.timedelta64(1, 'D') / 365.25
    snow = float((ds.scalarSnowfall_mean.fillna(0) * a.fillna(0)).sum([x for x in p.dims if x != 'time']).sum() * 86400 / ab)
    print(f'{k:24s} {str(ds.time[0].values)[:10]}..{str(ds.time[-1].values)[:10]}  P {tot / yrs:6.0f}  snow {snow / yrs:6.0f}')
