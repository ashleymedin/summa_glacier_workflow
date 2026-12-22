#!/usr/bin/env python3
"""Wolverine: the gauge's temperature trend by month, the air temperature's, and the most the fall of upland runoff could warm the gauge (all its potential energy kept as heat): tributary_heat.py <heat rerun folder>."""
import glob, sys
import netCDF4 as n, numpy as np, pandas as pd
sys.argv = [sys.argv[0], sys.argv[1]]
import io, contextlib, runpy
with contextlib.redirect_stdout(io.StringIO()):
    X = runpy.run_path(__file__.replace("tributary_heat", "season_years"))["X"]
d = n.Dataset([x for x in glob.glob(sys.argv[1] + "/output/*_day.nc") if "spinup" not in x][0])
A = np.ma.filled(d["DOMarea_mean"][:, :3, 0], np.nan); z = np.ma.filled(d["DOMelev_mean"][:, :3, 0], np.nan); s = np.ma.filled(d["scalarSWE_mean"][:, :3, 0], np.nan)
r = np.ma.filled(d["scalarAquiferBaseflow_mean"][:, :3, 0], np.nan)  # upland baseflow, m/s
m = np.maximum(-np.diff(s, axis=0, prepend=s[:1]), 0) / 86.4e6  # snow leaving the pack, m/s
p = np.ma.filled(d["scalarRainfall_mean"][:, :3, 0], np.nan) / 1000
w = (r + m + p) * A; drop = np.nansum(w * (z - 430), 1) / np.nansum(w, 1)
i = (pd.DatetimeIndex(pd.to_datetime(list(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))).round("h")) - pd.Timedelta("1h")).normalize()
X["drop"] = pd.Series(drop, index=i).reindex(X.index); X["Qup"] = (X.Qs - X.Qlake).clip(lower=0)
X["dT_fall"] = X.Qup / X.Qs * 9.81 * X["drop"] / 4184
g = X.groupby(X.index.month)[["To", "Ts", "bias", "Qs", "Qup", "drop", "dT_fall"]].mean(); g["bias_after"] = g.bias + g.dT_fall; print(g.round(2).to_string())
for k in ("To", "Ts", "Qo"):
    print("trend per decade", k, {mm: round(float(np.polyfit(y.index, y.values, 1)[0] * 10), 2) for mm in (6, 7, 8, 9) for y in [X[X.index.month == mm].groupby(X.index[X.index.month == mm].year)[k].mean().dropna()]})
