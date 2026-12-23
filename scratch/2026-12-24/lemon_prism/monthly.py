#!/usr/bin/env python3
"""Lemon trials against the gauge: flow volume ratio by month and applied water, WY2006-15 and WY2016-20, with the yearly correlation of volume: monthly.py <label> ..."""
import glob, sys; import netCDF4 as n, numpy as np, pandas as pd
tm = lambda d: pd.to_datetime(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)); dy = lambda t: (t - pd.Timedelta("9h30min")).normalize()
o = n.Dataset("data/domain_LemonCreek/observations/calibration/USGS_15052000_daily_flow.nc"); O = pd.Series(np.ma.filled(o["q_obs"][:].astype(float), np.nan), index=dy(tm(o)))
for l in sys.argv[1:]:
    f = [x for x in glob.glob(f"runs/lemon_stream_grus/onestage_rerun/sample_819_{l}/output/*_timestep.nc") if "spinup" not in x][0]; d, y = n.Dataset(f), n.Dataset(f.replace("_timestep", "_day")); Q = np.ma.filled(d["Q_reach"][:, :, 0].astype(float), 0); J = pd.DataFrame({"s": pd.Series(Q[:, int(Q.mean(0).argmax())], index=dy(tm(d))).groupby(level=0).mean(), "o": O}).dropna()["2005-10":"2020-09"]
    A = np.ma.filled(y["DOMarea_mean"][:].astype(float), 0); A = np.where((A > 0) & (A < 1e10), A, 0); t = tm(y); w = (t >= "2005-10") & (t < "2015-10"); X = {k: np.where(A > 0, np.ma.filled(y[f"scalar{k}_mean"][:].astype(float), 0), 0) * A for k in ("Rainfall", "Snowfall")}; an = lambda z: z.reshape(len(t), -1).sum(1)[w].mean() / A[0].sum() * 86400 * 365.25
    print(f"{l}: rain {an(X['Rainfall']):.0f}, upland snow {an(X['Snowfall'][:, :, :1]):.0f}, glacier snow {an(X['Snowfall'][:, :, 1:]):.0f} mm/yr")
    for a, b in (("2005-10", "2015-09"), ("2015-10", "2020-09")): K = J[a:b]; g = K.groupby(K.index.month).sum(); v = K.groupby(K.index.year + (K.index.month >= 10)).sum(); print(f"  {a}..{b} model/gauge by month {(g.s / g.o).round(2).tolist()}, yearly r {v.corr().iloc[0, 1]:.2f}, Sep-Nov NSE {(lambda q: 1 - ((q.s - q.o) ** 2).sum() / ((q.o - q.o.mean()) ** 2).sum())(K[K.index.month.isin([9, 10, 11])]):.2f}")
