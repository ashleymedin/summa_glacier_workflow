#!/usr/bin/env python3
"""Lemon June-September gauge minus model by applied rain over 3 days, WY2006-20, with the yearly gap against observed and forcing quantities: days.py <label>"""
import glob, sys; import netCDF4 as n, numpy as np, pandas as pd
l = sys.argv[1]; tm = lambda d: pd.to_datetime(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)); dy = lambda t: (t - pd.Timedelta("9h30min")).normalize(); F = lambda v: np.ma.filled(v[:].astype(float), np.nan)
o = n.Dataset("data/domain_LemonCreek/observations/calibration/USGS_15052000_daily_flow.nc"); O = pd.Series(F(o["q_obs"]), index=dy(tm(o)))
f = [x for x in glob.glob(f"runs/lemon_stream_grus/onestage_rerun/sample_819_{l}/output/*_timestep.nc") if "spinup" not in x][0]; d, y = n.Dataset(f), n.Dataset(f.replace("_timestep", "_day"))
A = F(y["DOMarea_mean"]); A = np.where((A > 0) & (A < 1e10), A, 0); B = A[0].sum(); t = tm(y); Q = np.nan_to_num(F(d["Q_reach"])[:, :, 0]); w = lambda k: (np.nan_to_num(F(y[k + "_mean"])) * A).sum((1, 2)) / B
X = pd.DataFrame({"rain": w("scalarRainfall") * 86400, "swe": w("scalarSWE")}, index=t.normalize() - pd.Timedelta("1D")); X["melt_snow"] = (-X.swe.diff()).clip(lower=0)
X["model"] = pd.Series(Q[:, int(Q.mean(0).argmax())], index=dy(tm(d))).groupby(level=0).mean() * 86400 / B * 1e3; X["gauge"] = O * 86400 / B * 1e3; X["gap"] = X.gauge - X.model; X["r3"] = X.rain.rolling(3).sum(); X["r5"] = X.rain.rolling(5).sum()
X = X["2005-10":"2020-09"].dropna(); S = X[X.index.month.isin([6, 7, 8, 9])]
print("days, mm/day means, by 3-day applied rain"); 
for mo in ([6], [7], [8], [9]): K = S[S.index.month.isin(mo)]; g = K.groupby(pd.cut(K.r3, [-1, 1, 5, 15, 40, 1e3])); r = g[["rain", "melt_snow", "model", "gauge", "gap"]].mean().round(1); r["days"] = g.size(); r["share_gap"] = (g.gap.sum() / K.gap.sum()).round(2); print("month", mo); print(r.to_string())
D = S[(S.r5 < 1)]; print("dry 5 days:", D.groupby(D.index.month)[["model", "gauge", "gap"]].agg("mean").round(1).to_string())
Y = X[X.index.month.isin([7, 8, 9])].groupby(lambda i: i.year)[["rain", "model", "gauge", "gap"]].sum().round(0); print(Y.to_string()); print(Y.corr().round(2).to_string())
