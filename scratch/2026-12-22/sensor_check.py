#!/usr/bin/env python3
"""Wolverine's gauge temperature against the Nellie Juan loggers: same-day differences by source and year, the coldest readings by year (a zero drift), and the trend at the neighbour sites."""
import netCDF4 as n, numpy as np, pandas as pd
pd.set_option("display.width", 200)
R = "data/domain_Wolverine/observations/"
d = n.Dataset(R + "calibration/USGS_15236900_daily_temperature.nc")
G = pd.Series(np.ma.filled(d["t_obs"][:].astype(float).ravel(), np.nan), index=pd.DatetimeIndex(pd.to_datetime(list(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True)))).normalize()).dropna()
print("gauge", G.index.min().date(), G.index.max().date(), len(G), {k: d.getncattr(k) for k in d.ncattrs()})
print("lowest and 5th percentile by year:\n", G.groupby(G.index.year).agg(["min", lambda x: x.quantile(.05), "size"]).round(2).T.to_string())
D = R + "stream_temperature/nellie_juan_2019-2024/"
w = pd.read_csv(D + "wolverine/nellieJuanRiverBasin_waterTemperature_wolverine_2019-2024.csv", parse_dates=["DateTime"])
for s, x in w.groupby("source"):
    y = x.set_index("DateTime").WT_degC.resample("D").mean().dropna(); j = pd.concat([y, G], axis=1, keys=["log", "usgs"]).dropna(); e = j.log - j.usgs
    print(s, len(y), y.index.min().date(), y.index.max().date(), "overlap", len(j)); print(e.groupby([e.index.year, e.index.month]).agg(["mean", "std", "size"]).round(2).T.to_string())
    print("   its coldest by year", y.groupby(y.index.year).min().round(2).to_dict())
for s in ("tundra", "shrub", "forest", "nellie"):
    y = pd.read_csv(D + f"{s}/nellieJuanRiverBasin_waterTemperature_{s}_2019-2024.csv", parse_dates=["DateTime"]).set_index("DateTime").WT_degC.resample("D").mean().dropna()
    print(s); print(y[y.index.month.isin([6, 7, 8, 9, 10, 11])].groupby([y.index.year[y.index.month.isin([6, 7, 8, 9, 10, 11])], y.index.month[y.index.month.isin([6, 7, 8, 9, 10, 11])]]).mean().unstack().round(1).to_string())
