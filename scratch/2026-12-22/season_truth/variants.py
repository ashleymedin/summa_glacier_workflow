#!/usr/bin/env python3
"""Bias of the daily mean, peak and low, the swing, and the trend at Wolverine's gauge for several runs of trial 1048, side by side by month, with discharge NSE and glacier balance: variants.py <dir with dv_0000{1,2,3}.rdb, dv_q.rdb> <case> ..."""
import glob, sys
import netCDF4 as n, numpy as np, pandas as pd
pd.set_option("display.width", 220); D = sys.argv[1]
def dt(d): return pd.DatetimeIndex(pd.to_datetime(list(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))).round("h"))
def dv(s, k): x = pd.read_csv(f"{D}/{s}.rdb", sep="\t", comment="#", dtype=str).iloc[1:]; return pd.to_numeric(x.set_index(pd.to_datetime(x.datetime))[[c for c in x if c.endswith("_" + k)][0]], errors="coerce")
O = pd.DataFrame({"max": dv("dv_00001", "00001"), "min": dv("dv_00002", "00002"), "mean": dv("dv_00003", "00003")}).dropna(); Q = dv("dv_q", "00003") * .0283168; T = {}
for c in sys.argv[2:]:
    p = glob.glob(f"runs/wolverine_stream_{c}/onestage_s43_rerun/sample_1048_heat/output/*.nc"); f = lambda k: n.Dataset([x for x in p if x.endswith(f"_{k}.nc") and "spinup" not in x][0])
    h = f("timestep"); i = dt(h) - pd.Timedelta("9h30min"); j = 0 if "trib" in c else -1; g = lambda v: pd.Series(np.ma.filled(h[v][:].astype(float), np.nan).reshape(len(i), -1)[:, j], index=i)
    s = g("T_reach") - 273.15; q = s.groupby(s.index.normalize()); J = O.join(pd.DataFrame({"xm": q.max(), "nm": q.min(), "mm": q.mean()})).dropna(); J = J[J.index.month.isin(range(5, 11))]; m = J.groupby(J.index.month); e = J.mm - J["mean"]
    R = pd.DataFrame({"mean": (m.mm.mean() - m["mean"].mean()), "peak": m.xm.mean() - m["max"].mean(), "low": m.nm.mean() - m["min"].mean(), "swing": (m.xm.mean() - m.nm.mean())})
    tr = lambda v, k: np.polyfit(*(lambda y: (y.index, y.values))(J[J.index.month == k][v].groupby(lambda t: t.year).mean()), 1)[0] * 10
    R["trend"] = [tr("mm", k) for k in R.index]; T[c] = R.stack(); qs = g("Q_reach"); qs = qs.groupby(qs.index.normalize()).mean(); a = pd.concat([Q, qs], axis=1, keys=["o", "m"]).dropna(); d = f("day")
    ty = np.ma.filled(d["domType"][:], -1); print(f"{c:12s} RMSE to Sep 2022 {np.sqrt((e[:'2022-09']**2).mean()):.2f}, after {np.sqrt((e['2022-10':]**2).mean()):.2f}; swing RMSE {np.sqrt((((J.xm - J.nm) - (J['max'] - J['min']))**2).mean()):.2f}; NSE {1 - ((a.o - a.m)**2).sum() / ((a.o - a.o.mean())**2).sum():.3f}")
m = J.groupby(J.index.month); T["gauge"] = pd.DataFrame({"mean": m["mean"].mean() * np.nan, "swing": m["max"].mean() - m["min"].mean(), "trend": [tr("mean", k) for k in m.groups]}).stack()
Z = pd.DataFrame(T); print("\n".join(f"{k}\n" + Z.xs(k, level=1).round(2).to_string() for k in ("mean", "peak", "low", "swing", "trend")))
