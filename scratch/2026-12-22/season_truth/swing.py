#!/usr/bin/env python3
"""Monthly mean, daily-peak and nightly-low bias, daily swing, and June-August trend of the gauge's water temperature in one or more runs, from USGS instantaneous values: swing.py <uv dir> <site> <hours behind UTC> <case/round_rerun/sample_n_label> ..."""
import glob, sys
import netCDF4 as n, numpy as np, pandas as pd
pd.set_option("display.width", 220); D, site, off = sys.argv[1], sys.argv[2], int(sys.argv[3])
def dt(d): return pd.DatetimeIndex(pd.to_datetime(list(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))).round("h"))
o = []
for f in sorted(glob.glob(f"{D}/uv_{site}_*.rdb")):
    try: x = pd.read_csv(f, sep="\t", comment="#", dtype=str).iloc[1:]
    except pd.errors.EmptyDataError: continue
    c = [k for k in x if k.endswith("_00010")]
    if c: o.append(pd.to_numeric(x.set_index(pd.to_datetime(x.datetime))[c].bfill(axis=1).iloc[:, 0], errors="coerce"))
o = pd.concat(o).dropna(); o = o[~o.index.duplicated()] - 0; h = o.resample("h").mean(); q = h.groupby(h.index.normalize())
d8 = pd.Timedelta("1h")  # the gauge's clock is daylight time in summer
O = pd.DataFrame({"mean": q.mean(), "max": q.max(), "min": q.min(), "n": q.count()}); O = O[O.n >= 22]; O["swing"] = O["max"] - O["min"]; hr = h.groupby([h.index.month, h.index.hour]).mean().unstack().dropna(how="all")
print("gauge days", len(O), "peak hour (local):", hr.idxmax(axis=1).to_dict(), "coldest hour", hr.idxmin(axis=1).to_dict())
for r in sys.argv[4:]:
    k = n.Dataset([x for x in glob.glob(f"runs/{r}/output/*_timestep.nc") if "spinup" not in x][0]); s = pd.Series(np.ma.filled(k["T_reach"][:].astype(float), np.nan).reshape(len(k["time"]), -1)[:, 0 if "_trib" in r else -1] - 273.15, index=dt(k) - pd.Timedelta(hours=off - 1) - pd.Timedelta("30min")); s = s[~s.index.duplicated()]
    g = s.groupby(s.index.normalize()); M = pd.DataFrame({"mean": g.mean(), "max": g.max(), "min": g.min()}); M["swing"] = M["max"] - M["min"]; J = O.join(M, rsuffix="_m").dropna(); m = J.groupby(J.index.month)
    sh = s[s.index.normalize().isin(J.index)]; sh = sh.groupby([sh.index.month, sh.index.hour]).mean().unstack().dropna(how="all")
    T = pd.DataFrame({"days": m.size(), "mean gauge": m["mean"].mean(), "bias mean": (J.mean_m - J["mean"]).groupby(J.index.month).mean(), "bias peak": (J.max_m - J["max"]).groupby(J.index.month).mean(), "bias low": (J.min_m - J["min"]).groupby(J.index.month).mean(), "swing gauge": m.swing.mean(), "swing model": m.swing_m.mean(), "peak hour": sh.idxmax(axis=1)})
    U = {"15236900": "Wolverine", "15052000": "LemonCreek", "15564879": "SlateCreek"}[site]; v = n.Dataset(f"data/domain_{U}/observations/calibration/USGS_{site}_daily_flow.nc"); qo = pd.Series(np.ma.filled(v["q_obs"][:].astype(float).ravel(), np.nan), index=dt(v).normalize()).dropna()
    qm = pd.Series(np.ma.filled(k["Q_reach"][:].astype(float), np.nan).reshape(len(k["time"]), -1)[:, 0 if "_trib" in r else -1], index=(dt(k) - pd.Timedelta("1h")).normalize()).groupby(level=0).mean(); F = pd.concat([qo, qm], axis=1, keys=["o", "m"]).dropna()["2005-10":]; ns = 1 - ((F.o - F.m) ** 2).sum() / ((F.o - F.o.mean()) ** 2).sum()
    e = J.mean_m - J["mean"]; print(f"\n{r}: NSE {ns:.2f}, flow {F.m.mean() / F.o.mean():.2f} of the gauge's; RMSE {np.sqrt((e**2).mean()):.2f} (to Sep 2022 {np.sqrt((e[:'2022-09']**2).mean()):.2f}, after {np.sqrt((e['2022-10':]**2).mean()):.2f})"); print(T.round(2).T.to_string())
    for mo in (6, 7, 8):
        y = J[J.index.month == mo].groupby(J.index[J.index.month == mo].year)[["mean", "mean_m", "swing", "swing_m"]].mean(); print(f"  month {mo} trend/decade: gauge {np.polyfit(y.index, y['mean'], 1)[0] * 10:.2f}, model {np.polyfit(y.index, y.mean_m, 1)[0] * 10:.2f}; swing {np.polyfit(y.index, y.swing, 1)[0] * 10:.2f}, {np.polyfit(y.index, y.swing_m, 1)[0] * 10:.2f}")
