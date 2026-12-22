#!/usr/bin/env python3
"""Wolverine's season and trend with the measured width, the imaged ice front and a tributary that warms only where its channels are imaged free of snow, added offline as increments on the reruns of trial 1048 (their sum, not a run); the heat a snow-covered channel would have gained against what melting its snow takes: combine.py <dir with dv_*.rdb>."""
import contextlib, glob, io, runpy, sys
import netCDF4 as n, numpy as np, pandas as pd
me = __file__; D = sys.argv[1]; sys.argv = ["lengthen.py", D, "11.5"]
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path(me.replace("combine", "lengthen"))
X, dt = G["X"], G["dt"]
def run(c, k=-1):
    h = n.Dataset([x for x in glob.glob(f"runs/wolverine_stream_{c}/onestage_s43_rerun/sample_1048_heat/output/*_timestep.nc") if "spinup" not in x][0]); i = (dt(h) - pd.Timedelta("9h30min")).normalize()
    return pd.Series(np.ma.filled(h["T_reach"][:].astype(float), np.nan).reshape(len(i), -1)[:, k] - 273.15, index=i).groupby(level=0).mean()
X["base"], X["trib"] = run("delta"), run("trib", 0); F = pd.read_csv("data/domain_Wolverine/observations/imagery/s2_snow_fraction.csv", index_col=0, parse_dates=True)["side channels"].dropna(); C = F.groupby(F.index.dayofyear).mean()
clim = C.rolling(15, center=True, min_periods=1).mean(); sf = pd.Series(np.interp(X.index.values.astype(float), F.index.values.astype(float), F.values), index=X.index); gap = pd.Series(np.interp(X.index.values.astype(float), F.index.values.astype(float), np.arange(len(F))), index=X.index)
near = np.array([np.abs((F.index - t).days).min() for t in X.index]); X["snow"] = np.where(near <= 20, sf, np.interp(X.index.dayofyear, clim.index, clim.values)); inc = X.trib - X.base; X = X[X.index.month.isin(range(5, 11))]
R = {"16t pick": X.base, "width": X.w, "width + front": X["w+real front"], "+ tributary": X["w+real front"] + inc, "+ tributary, snow": X["w+real front"] + inc * (1 - X.snow)}
rm = lambda e: np.sqrt((e ** 2).mean()); out = {}
for k, t in R.items():
    e = (t - X.obs).dropna(); o = {f"bias {m}": e[e.index.month == m].mean() for m in range(5, 11)}
    for m in (6, 7, 8, 9): y = t[t.index.month == m].groupby(lambda q: q.year).mean(); o[f"trend {m}"] = np.polyfit(y.index, y, 1)[0] * 10
    o["RMSE to Sep 2022"], o["RMSE after"] = rm(e[:"2022-09"]), rm(e["2022-10":]); out[k] = o
g = {f"trend {m}": np.polyfit(*(lambda y: (y.index, y))(X.obs[X.index.month == m].groupby(lambda q: q.year).mean()), 1)[0] * 10 for m in (6, 7, 8, 9)}; out["gauge"] = g; print(pd.DataFrame(out).loc[list(o)].round(2).to_string())
print("trends from 2018 on, no extrapolated front:"); print(pd.DataFrame({**{k: {m: np.polyfit(*(lambda y: (y.index, y))(t[(t.index.month == m) & (t.index.year >= 2018)].groupby(lambda q: q.year).mean()), 1)[0] * 10 for m in (6, 7, 8, 9)} for k, t in R.items()}, "gauge": {m: np.polyfit(*(lambda y: (y.index, y))(X.obs[(X.index.month == m) & (X.index.year >= 2018)].groupby(lambda q: q.year).mean()), 1)[0] * 10 for m in (6, 7, 8, 9)}}).round(2).to_string())
q = inc.reindex(X.index) * X.q * 4.186 * X.snow; E = (q * 86400 / 1e6).groupby(X.index.year).sum(); print("heat held back by snow, TJ a year (observed days):", E.round(1).to_dict(), "; 24 m of 1 m w.e. over 3.6 km melts with", round(3600 * 24 * 1000 * .3337e6 / 1e12, 1), "TJ")
X.to_csv(sys.argv[1] + "/combine.csv")
L = pd.read_csv("data/domain_Wolverine/observations/lake_area/wolverine_lake_sentinel2.csv", parse_dates=["date"]); L = L[(L.bad < .3) & L.date.dt.month.isin([5, 6, 7])]; print("lake box under snow or ice, June mean by year:", L[L.date.dt.month == 6].groupby(L.date.dt.year).snow.agg(["mean", "size"]).round(2).T.to_string())
