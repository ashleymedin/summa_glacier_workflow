#!/usr/bin/env python3
"""What the gauge's season would be if the upland's groundwater left at the temperature of the soil at one depth, not the aquifer's, on the measured-width runs with layer temperatures (label soilT); offline, the reach's cooling of the change ignored: shallow_path.py."""
import glob
import netCDF4 as n, numpy as np, pandas as pd
pd.set_option("display.width", 220); Z = [.0125, .0625, .175, .375, .75, 1.25, 2.0, 3.25]
def dt(d): return pd.DatetimeIndex(pd.to_datetime(list(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True)))).round("h")
def ob(dom, u, f, v): d = n.Dataset(f"data/domain_{dom}/observations/calibration/USGS_{u}_daily_{f}.nc"); return pd.Series(np.ma.filled(d[v][:].astype(float).ravel(), np.nan), index=dt(d).normalize()).dropna().groupby(level=0).mean()
for r, dom, u in (("wolverine_stream_w/onestage_s43_rerun/sample_1048_soilT", "Wolverine", "15236900"), ("lemon_stream_grus_w/onestage_rerun/sample_819_soilT", "LemonCreek", "15052000")):
    o = lambda k: n.Dataset([x for x in glob.glob(f"runs/{r}/output/*_{k}.nc") if "spinup" not in x][0]); d, h = o("day"), o("timestep"); j = (dt(d) - pd.Timedelta("1h")).normalize(); i = (dt(h) - pd.Timedelta("9h30min")).normalize()
    V = lambda v: np.ma.filled(d[v + "_mean"][:].astype(float), np.nan); ty = np.ma.filled(d["domType"][:], -1); st = [tuple(x) for x in np.argwhere(ty == 6)]; up = [tuple(x) for x in np.argwhere(ty == 1) if x[0] not in [s[0] for s in st]]
    A = np.ma.filled(d["DOMarea_mean"][:].astype(float), np.nan) if "DOMarea_mean" in d.variables else None; X = pd.DataFrame(index=j); q = np.zeros(len(j)); qa = np.zeros(len(j)); qz = np.zeros((len(j), 8)); LT = d["mLayerTemp"]
    for a, b in up:
        w = V("scalarAquiferBaseflow")[:, a, b] * A[:, a, b]; w = np.nan_to_num(w); t = np.ma.filled(LT[:, :, a, b].astype(float), np.nan); t[t < 100] = np.nan; m = np.isfinite(t).sum(1); s = np.stack([t[np.arange(len(j)), np.clip(m - 13 + k, 0, 28)] for k in range(8)], 1) - 273.15
        q += w; qa += w * (V("scalarAquiferTemp")[:, a, b] - 273.15); qz += np.nan_to_num(w[:, None] * np.maximum(s, 0))
    s = pd.Series(np.ma.filled(h["T_reach"][:].astype(float), np.nan).reshape(len(i), -1)[:, -1] - 273.15, index=i).groupby(level=0).mean(); X["Q"] = V("scalarStreamOutflow")[:, st[-1][0], st[-1][1]]; X["Ts"] = s; X["To"] = ob(dom, u, "temperature", "t_obs"); X["Qo"] = ob(dom, u, "flow", "q_obs"); X["q"] = q
    X["Tz aquifer"] = qa / np.maximum(q, 1e-9)
    for k in range(8): X[f"Tz {Z[k]:g} m"] = qz[:, k] / np.maximum(q, 1e-9)
    X = X.dropna(); X = X[X.index.month.isin(range(5, 12))]; g = X.index.month; print("\n" + r); print("temperature of the water by where it leaves"); c = [x for x in X if x[:2] == "Tz"]; print(X[c + ["q", "Q", "Qo"]].groupby(g).mean().round(2).T.to_string())
    B = {}
    for x in c: e = X.Ts + X.q * (X[x] - X["Tz aquifer"]) / X.Q.clip(lower=.2) - X.To; B[x[3:]] = {**e.groupby(g).mean().to_dict(), "RMSE": np.sqrt((e[g < 11] ** 2).mean())}
    print("bias"); print(pd.DataFrame(B).T.round(2).to_string())
