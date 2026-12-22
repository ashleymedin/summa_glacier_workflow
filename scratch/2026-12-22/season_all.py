#!/usr/bin/env python3
"""Monthly water temperature bias (K) and flow at the gauge for every 16t pick rerun with label heat, with the days, years and between-year spread behind each month: season_all.py."""
import glob, os
import netCDF4 as n, numpy as np, pandas as pd
pd.set_option("display.width", 220)
G = {"wolverine": ("Wolverine", "15236900"), "gulkana": ("Gulkana", "15478040"), "lemon": ("LemonCreek", "15052000"), "slate": ("SlateCreek", "15564879")}
def dt(d): return pd.DatetimeIndex(pd.to_datetime(list(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))).round("h"))
def ob(dom, u, f, v): d = n.Dataset(f"data/domain_{dom}/observations/calibration/USGS_{u}_daily_{f}.nc"); return pd.Series(np.ma.filled(d[v][:].astype(float).ravel(), np.nan), index=dt(d).normalize()).dropna().groupby(level=0).mean()
for r in ["wolverine_stream_delta", "wolverine_general_stream", "gulkana_stream", "gulkana_general_stream", "lemon_stream_grus", "lemon_general_stream", "slate_added_stream", "slate_general_stream"]:
    dom, u = G[r.split("_")[0]]
    f = glob.glob(f"runs/{r}/onestage*_rerun/sample_*_heat"); assert len(f) == 1, f
    h = n.Dataset([x for x in glob.glob(f[0] + "/output/*_timestep.nc") if "spinup" not in x][0]); i = (dt(h) - pd.Timedelta("1h")).normalize()
    S = pd.DataFrame({k: np.ma.filled(h[k][:].astype(float), np.nan).reshape(len(i), -1)[:, -1] for k in ("T_reach", "Q_reach")}, index=i).groupby(level=0).mean()
    X = pd.concat([ob(dom, u, "temperature", "t_obs").rename("To"), ob(dom, u, "flow", "q_obs").rename("Qo"), S], axis=1)
    X["Ts"] = X.T_reach - 273.15; X = X[X.To.notna() & X.Ts.notna()]; X["b"] = X.Ts - X.To
    m = X.groupby(X.index.month); y = X.groupby([X.index.month, X.index.year]).b.mean()
    o = pd.DataFrame({"days": m.size(), "years": y.groupby(level=0).size(), "To": m.To.mean(), "Ts": m.Ts.mean(), "bias": m.b.mean(), "lo yr": y.groupby(level=0).min(), "hi yr": y.groupby(level=0).max(), "Qo": m.Qo.mean(), "Qs": m.Q_reach.mean()})
    print(f"\n== {r} {f[0].split('/')[2]} {os.path.basename(f[0])} RMSE {np.sqrt((X.b**2).mean()):.2f} bias {X.b.mean():.2f}"); print(o.round(2).T.to_string())
