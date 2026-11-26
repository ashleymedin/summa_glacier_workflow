"""Lemon Creek 1280 m USGS station (582202134215701, from 17 Jul 2026) against Juneau Airport (GHCN-Daily USW00025309, 6 m; ISD stops Aug 2025):
daily precipitation, local days 18 Jul - 30 Sep 2026, both as caught."""
import pandas as pd
W = '../../..'
s = pd.read_csv(f'{W}/data/domain_LemonCreek/observations/stations/1280/LVL2/lemoncreek1280_hourly_LVL2_2026.csv', parse_dates=['local_time']).set_index('local_time').Precip_Incremental
sd = s.shift(-1, freq='h').resample('D').sum(min_count=20)  # stamped at the hour's end
a = pd.read_csv('airport_daily_2026.csv', parse_dates=['DATE']).set_index('DATE').PRCP
d = pd.DataFrame({'s1280': sd, 'air': a}).loc['2026-07-18':'2026-09-30'].dropna()
print(len(d), 'days', d.sum().round(0).to_dict(), 'ratio', round(d.s1280.sum() / d.air.sum(), 2), 'daily r', round(d.corr().iloc[0, 1], 2))
m = d.resample('MS').sum(); m['ratio'] = m.s1280 / m.air; print(m.round(2))
