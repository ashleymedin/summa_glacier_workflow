#!/usr/bin/env python3
"""Discharge and stream temperature of reruns against the gauges, calibration years and after: score.py <run folder> ..."""
import glob, sys, warnings; warnings.filterwarnings("ignore")
import netCDF4 as n, numpy as np, pandas as pd
tm = lambda d: pd.to_datetime(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)); G = {"wolverine": ("Wolverine", "15236900"), "gulkana": ("Gulkana", "15478040"), "lemon": ("LemonCreek", "15052000"), "slate": ("SlateCreek", "15564879")}; dy = lambda t: (t - pd.Timedelta("9h30min")).normalize()
for r in sys.argv[1:]:
    k, st = G[r.split("_")[0]]; f = [x for x in glob.glob(f"runs/{r}/output/*_timestep.nc") if "spinup" not in x][0]; d = n.Dataset(f); y = n.Dataset(f.replace("_timestep", "_day")); A = np.ma.filled(y["DOMarea_mean"][0].astype(float), 0); S = A[(A > 0) & (A < 1e10)].sum(); T = dy(tm(d))
    if "Q_reach" in d.variables: Q = np.ma.filled(d["Q_reach"][:, :, 0].astype(float), 0); g = int(Q.mean(0).argmax()); Q = Q[:, g]
    else: Q = np.ma.filled(d["averageRoutedRunoff"][:].astype(float), 0).reshape(len(T), -1)[:, 0] * S
    def ob(q): o = n.Dataset(f"data/domain_{k}/observations/calibration/USGS_{st}_daily_{q}.nc"); v = [x for x in o.variables if x.endswith("_obs")][0]; s = pd.Series(np.ma.filled(o[v][:].astype(float), np.nan), index=dy(tm(o))); return s - 273.15 if s.max() > 200 else s
    X = pd.DataFrame({"s": pd.Series(Q, index=T).groupby(level=0).mean(), "o": ob("flow")}).dropna(); e = "2020-09" if k == "LemonCreek" else "2026-09"; o = []
    for a, b in (("2005-10", "2015-09"), ("2015-10", e)): J = X[a:b]; o.append(f"NSE {1 - ((J.s - J.o) ** 2).sum() / ((J.o - J.o.mean()) ** 2).sum():.2f} volume {J.s.sum() / J.o.sum():.2f}")
    t = ""
    if "T_reach" in d.variables: E = (pd.Series(np.ma.filled(d["T_reach"][:, g].astype(float), np.nan) - 273.15, index=T).groupby(level=0).mean() - ob("temperature")).dropna(); t = f" | T RMSE {np.sqrt((E[:'2022-09'] ** 2).mean()):.2f} / {np.sqrt((E['2022-10':] ** 2).mean()):.2f}, Jun-Sep bias {E.groupby(E.index.month).mean().loc[6:9].round(2).tolist()}"
    c = n.Dataset(glob.glob(f"runs/{r}/output/*_calibration.nc")[0])["objective"]; tg = [q.strip() for q in c.target.split(",")]; m = {q: round(float(v)) for q, v in zip(tg, c[:].ravel()) if "mass" in q or "wgms" in q}
    print(f"{r.split('/')[0]:22s}{r.split('sample_')[1]:13s} WY06-15 {o[0]} | after {o[1]}{t} | balance after, mm {m}")
