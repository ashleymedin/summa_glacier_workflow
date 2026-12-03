"""Lemon Creek forcing: raw ERA5+CHELSA (lemon_general_grus) vs station_corrected (lemon_grus_snow), WY2006-21 means per HRU, against gauge runoff."""
import glob, numpy as np, pandas as pd, xarray as xr
W = '/Users/amedin/Research/SummaSundials/summa_glacier_workflow'
SRC = {'general': f'{W}/data/domain_LemonCreek_general_grus/forcing/SUMMA_input',
       'raw_grus': f'{W}/data/domain_LemonCreek_grus/forcing/SUMMA_input',
       'corrected': f'{W}/data/domain_LemonCreek_grus/forcing/SUMMA_input/station_corrected',
       'stakesrain': f'{W}/data/domain_LemonCreek_grus/forcing/SUMMA_input/station_corrected_stakesrain'}
att = xr.open_dataset(f'{W}/runs/lemon_grus_snow/summa_inputs/attributes.nc')
area = att.HRUarea.values; elev = att.elevation.values
def load(d):
    ds = xr.open_mfdataset(sorted(glob.glob(f'{d}/*_2*.nc')), combine='by_coords')[['pptrate', 'airtemp']]
    ds = ds.sel(time=slice('2005-10-01', '2021-09-30')).load()
    wy = ds.time.dt.year + (ds.time.dt.month >= 10)
    p = (ds.pptrate * 3600).groupby(wy).sum('time')            # mm per water year
    snow = (ds.pptrate * 3600).where(ds.airtemp < 273.16).groupby(wy).sum('time')
    jja = ds.airtemp.where(ds.time.dt.month.isin([6, 7, 8])).mean('time') - 273.15
    djf = ds.airtemp.where(ds.time.dt.month.isin([12, 1, 2])).mean('time') - 273.15
    return p.mean('group').values, snow.mean('group').values, jja.values, djf.values, (p * area).sum('hru') / area.sum()
rows, basin = {}, {}
for k, d in SRC.items():
    p, s, jja, djf, b = load(d)
    rows[k] = pd.DataFrame({'P mm': p.round(), 'snow<0C mm': s.round(), 'JJA C': jja.round(2), 'DJF C': djf.round(2)})
    basin[k] = b.to_series()
print('HRU elev (m):', elev.round().astype(int), ' area km2:', (area / 1e6).round(2))
for k, df in rows.items(): print(f'\n{k}\n', df.to_string())
q = xr.open_dataset(f'{W}/data/domain_LemonCreek/observations/calibration/USGS_15052000_daily_flow.nc')
out = pd.DataFrame(basin).round()
if q is not None:
    v = 'q_obs'; s = q[v].to_series().loc['2005-10-01':'2021-09-30']
    wy = s.index.year + (s.index.month >= 10)
    out['Q mm'] = (s.groupby(wy).mean().where(s.groupby(wy).count() > 330) * 86400 * 365.25 / area.sum() * 1e3).round()
print('\nbasin-mean water-year precipitation vs gauge runoff (mm)\n', out.to_string()); print(out.mean().round())
