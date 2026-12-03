"""Slate Creek WY2006-11: raw forcing (general data, CHELSA precipitation) at the basin and its lowest HRU, Coldfoot SNOTEL 958 (326 m, at the gauge) PRCPSA, and gauge runoff."""
import glob, json, pandas as pd, xarray as xr
W = '/Users/amedin/Research/SummaSundials/summa_glacier_workflow'; H = f'{W}/scratch/2026-12-03/lemon_forcing'
att = xr.open_dataset(f'{W}/data/domain_SlateCreek/settings/SUMMA/attributes.nc'); area = att.HRUarea.values; z = att.elevation.values
land = area > 0
p = xr.open_mfdataset(sorted(glob.glob(f'{W}/data/domain_SlateCreek/forcing/SUMMA_input/*_2*.nc')), combine='by_coords').pptrate.sel(time=slice('2005-10-01', '2011-09-30')).load()
wyp = (p * 3600).groupby(p.time.dt.year + (p.time.dt.month >= 10)).sum('time')
basin = (wyp * area).sum('hru') / area.sum(); low = wyp.isel(hru=int(z.argmin()))
e = [e for e in json.load(open(f'{H}/prec_958.json'))[0]['data'] if e['stationElement']['elementCode'] == 'PRCPSA'][0]
v = pd.Series({x['date']: x.get('value') for x in e['values']}, dtype=float); v.index = pd.to_datetime(v.index); v *= 25.4
g = v.groupby(v.index.year + (v.index.month >= 10)); sn = g.sum().where(g.count() > 330)
q = xr.open_dataset(f'{W}/data/domain_SlateCreek/observations/calibration/USGS_15564879_daily_flow.nc').q_obs.to_series()
g = q.groupby(q.index.year + (q.index.month >= 10)); Q = (g.mean() * 86400 * 365.25 / area.sum() * 1e3).where(g.count() > 330)
t = pd.DataFrame({'forcing_basin': basin.to_series(), f'forcing_lowest_{z.min():.0f}m': low.to_series(), 'coldfoot_snotel': sn, 'Q': Q}).loc[2006:2011].round()
print(f'HRU elevations {z.round().astype(int)}, basin {area.sum() / 1e6:.0f} km2'); print(t.to_string()); print(t.mean().round().to_string())
print('Q count/yr', g.count().loc[2006:2011].to_dict())
