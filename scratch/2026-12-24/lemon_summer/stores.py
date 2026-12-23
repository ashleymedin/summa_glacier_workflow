#!/usr/bin/env python3
"""Lemon five-day flow response to applied rain by model component, and each component's monthly flow, mm, WY2006-20: stores.py <label>"""
import glob, sys; import netCDF4 as n, numpy as np, pandas as pd
F = lambda v: np.nan_to_num(np.ma.filled(v[:].astype(float), np.nan))
y = n.Dataset([x for x in glob.glob(f"../../../runs/lemon_stream_grus/onestage_rerun/sample_819_{sys.argv[1]}/output/*_day.nc") if "spinup" not in x][0]); t = pd.to_datetime(n.num2date(y["time"][:], y["time"].units, only_use_cftime_datetimes=False)).normalize() - pd.Timedelta("1D")
A = F(y["DOMarea_mean"]); A = np.where((A > 0) & (A < 1e10), A, 0); B = A[0].sum(); r = F(y["scalarRainfall_mean"]) * A * 86400
g = [int(v) for v in y["gruId"][:]]; hg = {1: [1, 2, 8], 2: [3, 4, 9], 3: [5, 6, 7, 10]}; H = [int(v) for v in y["hruId"][:]]; a = np.array([A[0][[H.index(h) for h in hg[k]]].sum() for k in g]); print("GRU", g, "km2", (a / 1e6).round(1), "HRU", H)
X = pd.DataFrame({"up": r[:, :, 0].sum(1) / B, "gl": r[:, :, 1:].sum((1, 2)) / B}, index=t)
for c, v in (("surface", "basin__SurfaceRunoff_mean"), ("aquifer", "basin__AquiferBaseflow_mean"), ("glacier", "glacierRoutedRunoff_mean")): X[c] = (F(y[v]) * a).sum(1) / B * 8.64e7
X["rain"] = X.up + X.gl; X = X["2005-10":"2020-09"]; m = X.groupby(X.index.month).sum() / 15; print(m.round(0).astype(int).to_string())
for mo in (7, 8, 9):
    o = []
    for c, R in (("surface", "up"), ("aquifer", "up"), ("glacier", "gl")): Z = pd.concat([X[c]] + [X[R].shift(k) for k in range(5)] + [X[c].shift(5)], axis=1); Z.insert(1, "one", 1.0); Z = Z[X.index.month == mo].dropna().values; o.append(f"{c} {np.linalg.lstsq(Z[:, 1:], Z[:, 0], rcond=None)[0][1:6].sum():.2f} per mm on {R}")
    print(mo, o)
