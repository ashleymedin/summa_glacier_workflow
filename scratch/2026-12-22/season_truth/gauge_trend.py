#!/usr/bin/env python3
"""The gauge's own trend and what moves with it: monthly means by year of water temperature and flow at the gauge, the basin's forcing air temperature and the model's temperature, reach open length, lake area and upland SWE; trends with their standard errors and the correlation of detrended years: gauge_trend.py."""
import glob
import netCDF4 as n, numpy as np, pandas as pd
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
def dt(d): return pd.DatetimeIndex(pd.to_datetime(list(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))).round("h"))
def ob(dom, u, f, v): d = n.Dataset(f"data/domain_{dom}/observations/calibration/USGS_{u}_daily_{f}.nc"); return pd.Series(np.ma.filled(d[v][:].astype(float).ravel(), np.nan), index=dt(d).normalize()).dropna().groupby(level=0).mean()
for r, dom, u, s in (("wolverine_stream_delta", "Wolverine", "15236900", "onestage_s43_rerun/sample_1048_heat"), ("lemon_stream_grus", "LemonCreek", "15052000", "onestage_rerun/sample_819_heat")):
    g = lambda k: n.Dataset([x for x in glob.glob(f"runs/{r}/{s}/output/*_{k}.nc") if "spinup" not in x][0])
    h, d = g("timestep"), g("day"); i = (dt(h) - pd.Timedelta("1h")).normalize(); j = (dt(d) - pd.Timedelta("1h")).normalize()
    T = pd.Series(np.ma.filled(h["T_reach"][:].astype(float), np.nan).reshape(len(i), -1)[:, -1] - 273.15, index=i).groupby(level=0).mean()
    ty = np.ma.filled(d["domType"][:], -1); V = lambda v: np.ma.filled(d[v + "_mean"][:].astype(float), np.nan); A = V("DOMarea"); swe = V("scalarSWE")
    F = sorted(glob.glob(f"runs/{r}/forcing/*.nc")); ta = []
    for f in F:
        q = n.Dataset(f); x = q["airtemp"][:].reshape(len(q["time"]), -1).mean(1); ta.append(pd.Series(np.ma.filled(x, np.nan), index=(dt(q) - pd.Timedelta("1h")).normalize()))
    X = pd.concat([ob(dom, u, "temperature", "t_obs").rename("To"), ob(dom, u, "flow", "q_obs").rename("Qo"), T.rename("Ts"), pd.concat(ta).groupby(level=0).mean().rename("Tair") - 273.15], axis=1)
    for k, (a, b) in enumerate(np.argwhere(ty == 6)): X[f"reach{k}"] = pd.Series(A[:, a, b], index=j)
    for k, (a, b) in enumerate(np.argwhere(ty == 5)): X[f"lake{k}"] = pd.Series(A[:, a, b], index=j) / 1e4
    up = ty == 1; print(r, "upland domains", np.argwhere(up).tolist(), "elev", V("DOMelev")[-1][up].round()); X["SWEup"] = pd.Series(np.nansum(np.where(up, swe * A, 0), axis=(1, 2)) / np.nansum(np.where(up, A, 0), axis=(1, 2)), index=j)
    X = X[X.To.notna()]
    for m in range(4, 12):
        Y = X[X.index.month == m]; c = Y.To.groupby(Y.index.year).size(); Y = Y.groupby(Y.index.year).mean()[c >= 20]
        if len(Y) < 6: continue
        t = Y.index.values - Y.index.values.mean(); o = {}
        for k in Y:
            y = Y[k].values.astype(float)
            if not np.isfinite(y).all(): continue
            p = np.polyfit(t, y, 1); e = y - np.polyval(p, t); o[k] = (p[0] * 10, 10 * np.sqrt((e @ e) / (len(t) - 2) / (t @ t)), np.nan if e.std() < 1e-9 else np.corrcoef(e, Y.To - np.polyval(np.polyfit(t, Y.To, 1), t))[0, 1])
        print(f"\n{r} month {m}, {len(Y)} years"); print(Y.round(2).to_string()); print(pd.DataFrame(o, index=["trend/decade", "se", "detr r with To"]).round(2).to_string())
