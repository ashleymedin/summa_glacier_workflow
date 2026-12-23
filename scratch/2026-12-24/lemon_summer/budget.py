#!/usr/bin/env python3
"""Lemon monthly water budget, mm over the basin, WY2006-15 or the years given: budget.py <label> [first last]"""
import glob, sys; import netCDF4 as n, numpy as np, pandas as pd
l = sys.argv[1]; a, b = (sys.argv[2:4] + ["2005-10", "2015-09"])[:2] if len(sys.argv) > 3 else ("2005-10", "2015-09")
tm = lambda d: pd.to_datetime(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)); dy = lambda t: (t - pd.Timedelta("9h30min")).normalize()
F = lambda v: np.ma.filled(v[:].astype(float), np.nan)
o = n.Dataset("data/domain_LemonCreek/observations/calibration/USGS_15052000_daily_flow.nc"); O = pd.Series(F(o["q_obs"]), index=dy(tm(o)))
f = [x for x in glob.glob(f"runs/lemon_stream_grus/onestage_rerun/sample_819_{l}/output/*_timestep.nc") if "spinup" not in x][0]; d, y = n.Dataset(f), n.Dataset(f.replace("_timestep", "_day"))
for v in ("basin__SurfaceRunoff_mean", "basin__AquiferBaseflow_mean", "glacierRoutedRunoff_mean", "basin__GlacierMassChange_mean", "scalarGlacierMelt_mean", "scalarAquiferStorage_mean", "scalarRainfall_mean"): print(v, y[v].units, "|", getattr(y[v], "long_name", ""))
print("domType", y["domType"][:].tolist(), "upArea km2", (d["upArea"][:] / 1e6).round(1).tolist())
A = F(y["DOMarea_mean"]); A = np.where((A > 0) & (A < 1e10), A, 0); B = A[0].sum(); t = tm(y); Q = np.nan_to_num(F(d["Q_reach"])[:, :, 0]); j = int(Q.mean(0).argmax())
print("domain areas km2", (A[0] / 1e6).round(2).tolist(), "basin", round(B / 1e6, 1))
w = lambda k: (np.where(A > 0, np.nan_to_num(F(y[f"{k}_mean"])), 0) * A)
R, S, M, W, G = (w(k) for k in ("scalarRainfall", "scalarSnowfall", "scalarGlacierMelt", "scalarSWE", "scalarAquiferStorage"))
X = pd.DataFrame({"rain_up": R[:, :, 0].sum(1), "rain_gl": R[:, :, 1:].sum((1, 2)), "snow_up": S[:, :, 0].sum(1), "snow_gl": S[:, :, 1:].sum((1, 2)), "glmelt_raw": M.sum((1, 2)), "dSWE_up": np.gradient(W[:, :, 0].sum(1)) / 86400, "dSWE_gl": np.gradient(W[:, :, 1:].sum((1, 2))) / 86400, "dAq": np.gradient(G.sum((1, 2))) / 86400}, index=t) / B * 86400
X["dAq"] *= 1000; X["model"] = pd.Series(Q[:, j], index=dy(tm(d))).groupby(level=0).mean() * 86400 / B * 1e3; X["gauge"] = O * 86400 / B * 1e3
X["gap"] = X.gauge - X.model; X = X[a:b]; ny = len(X) / 365.25
m = X.groupby(X.index.month).sum() / ny; m = m.loc[[10, 11, 12, *range(1, 10)]]; m.loc["yr"] = m.sum(); print(m.round(0).astype(int).to_string())
