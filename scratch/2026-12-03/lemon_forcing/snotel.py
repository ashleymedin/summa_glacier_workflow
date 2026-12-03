"""Lemon Creek water years against nearby gauges: Long Lake SNOTEL (1001, 256 m, 38 km SE) and Heen Latinee SNOTEL (1270, 640 m, 46 km NW),
NRCS AWDB PRCPSA (prec_*.json, fetched 3 Dec 2026), Juneau Airport hourly catch, and the gauge's runoff (mm over 31.9 km2)."""
import glob, json, os, pandas as pd, xarray as xr
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(H, '..', '..', '..')
wy = lambda s: s.index.year + (s.index.month >= 10)
def snotel(st):
    e = [e for e in json.load(open(f'{H}/prec_{st}.json'))[0]['data'] if e['stationElement']['elementCode'] == 'PRCPSA'][0]
    v = pd.Series({x['date']: x.get('value') for x in e['values']}, dtype=float); v.index = pd.to_datetime(v.index)
    g = (v * 25.4).groupby(wy(v)); return g.sum().where(g.count() > 330)
a = pd.concat([pd.read_csv(f, usecols=['local_time', 'Precip_Incremental']) for f in sorted(glob.glob(f'{W}/data/domain_LemonCreek/observations/stations/6/LVL2/*.csv'))])
a = a.set_index(pd.to_datetime(a.local_time)).Precip_Incremental; g = a.groupby(wy(a)); air = g.sum().where(g.count() > 330 * 20)
q = xr.open_dataset(f'{W}/data/domain_LemonCreek/observations/calibration/USGS_15052000_daily_flow.nc').q_obs.to_series()
g = q.groupby(wy(q)); Q = (g.mean() * 86400 * 365.25 / 31.9e6 * 1e3).where(g.count() > 330)
t = pd.DataFrame({'airport': air, 'long_lake': snotel('1001'), 'heen_latinee': snotel('1270'), 'Q': Q}).loc[2006:2025].round()
print(t.to_string()); print('mean WY2006-21\n', t.loc[2006:2021].mean().round().to_string())
print('Q/long_lake', (t.Q / t.long_lake).loc[2006:2021].mean().round(2), ' Q/airport', (t.Q / t.airport).loc[2006:2021].mean().round(2))
print('correlation with Q (WY2006-21)\n', t.loc[2006:2021].corr()['Q'].round(2).to_string())
