#!/usr/bin/env python3
"""June, July, August and October by year at Wolverine's gauge: observed and simulated temperature and flow, the simulated lake outflow and area, and the extra lake area the misfit would need: season_years.py <heat rerun folder>."""
import glob, sys
import netCDF4 as n, numpy as np, pandas as pd
pd.set_option("display.width", 220)
OBS = "data/domain_Wolverine/observations/calibration/USGS_15236900_daily_"
def dt(d): return pd.DatetimeIndex(pd.to_datetime(list(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))).round("h"))
def ob(f, v): d = n.Dataset(OBS + f); return pd.Series(np.ma.filled(d[v][:].astype(float).ravel(), np.nan), index=dt(d).normalize()).dropna().groupby(level=0).mean()
d = n.Dataset([x for x in glob.glob(sys.argv[1] + "/output/*_day.nc") if "spinup" not in x][0]); i = (dt(d) - pd.Timedelta("1h")).normalize()
g = lambda v, h, k: pd.Series(np.ma.filled(d[v + "_mean"][:, h, k].astype(float), np.nan), index=i)
X = pd.DataFrame({"To": ob("temperature.nc", "t_obs"), "Qo": ob("flow.nc", "q_obs"), "Ts": g("scalarStreamTemp", 3, 1) - 273.15, "Qs": g("scalarStreamOutflow", 3, 1),
                  "Tlake": g("scalarStreamTemp", 0, 3) - 273.15, "Qlake": g("scalarStreamOutflow", 0, 3), "lakearea": g("DOMarea", 0, 3), "icelake": g("scalarLakeIceThick", 0, 3), "sun": g("scalarGroundAbsorbedSolar", 0, 3),
                  "flux": sum(g(v, 0, 3) for v in ("scalarGroundAbsorbedSolar", "scalarLWNetGround", "scalarSenHeatGround", "scalarLatHeatGround"))})
X = X[X.To.notna() & X.Ts.notna()]
X["bias"] = X.Ts - X.To; X["Hmiss"] = -(X.To * X.Qo - X.Ts * X.Qs) * -4.18  # MW of heat above 0 degC the gauge carries and the model does not
for m in (6, 7, 8, 10):
    Y = X[X.index.month == m].groupby(X.index[X.index.month == m].year).mean(); Y["area_needed"] = Y.Hmiss * 1e6 / Y.flux
    print(f"month {m}"); print(Y.round(2).to_string())
s = X[X.index.month.isin([6, 7, 8, 9])]
print("daily JJAS correlation of bias:", s[["Qo", "Qs", "Ts", "To", "icelake", "sun"]].assign(yr=s.index.year, dQ=s.Qs - s.Qo).corrwith(s.bias).round(2).to_dict())
