"""Round-15 pick 406 of slate_added_stream on elevation-band HRUs against valley floor/upland/alpine HRUs: discharge, water T."""
from netCDF4 import Dataset, num2date
import numpy as np, pandas as pd
R = 'runs/slate_added_stream/calibration_r15_rerun'
O = 'data/domain_SlateCreek/observations/calibration'
when = lambda d: pd.to_datetime(num2date(d['time'][:], d['time'].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))
def obs(f):
    o = Dataset(f'{O}/{f}'); v = [k for k in o.variables if k not in ('time', 'time_bnds')][0]
    return pd.Series(np.ma.filled(o[v][:].astype(float), np.nan), index=when(o)).resample('D').mean()
Q, T, S = {}, {}, {}
for s in ('bands', 'valley'):
    d = Dataset(f'{R}/sample_406_{s}/output/slate_added_stream_rank0001_sample000001_timestep.nc'); t = when(d)
    Q[s] = pd.Series(np.ma.filled(d['Q_reach'][:, 2, 0].astype(float), np.nan), index=t).resample('D').mean()
    T[s] = pd.Series(np.ma.filled(d['T_reach'][:, 2].astype(float), np.nan) - 273.16, index=t).resample('D').mean()
import sys
cal = slice(*(sys.argv[1:3] if len(sys.argv) > 2 else ('2005-10-01', '2015-09-30')))
def nse(sim, ob):
    df = pd.DataFrame({'s': sim, 'o': ob}).loc[cal].dropna()
    return 1 - ((df.s - df.o) ** 2).sum() / ((df.o - df.o.mean()) ** 2).sum(), df
q_obs, t_obs = obs('USGS_15564879_daily_flow.nc'), obs('USGS_15564879_daily_temperature.nc')
for s in Q:
    n, df = nse(Q[s], q_obs)
    print(f'{s}: discharge NSE {n:.3f}, volume ratio {df.s.sum() / df.o.sum():.3f}')
m = pd.DataFrame(Q | {'obs': q_obs}).loc[cal].dropna()
print('discharge by month, m3/s'); print(m.groupby(m.index.month).mean().loc[[5, 6, 7, 8, 9, 10]].round(2))
t = pd.DataFrame(T | {'obs': t_obs}).loc[cal].dropna()
print('water temperature by month, C, and RMSE'); print(t.groupby(t.index.month).mean().round(2))
print({s: round(float(np.sqrt(((t[s] - t.obs) ** 2).mean())), 3) for s in T})
