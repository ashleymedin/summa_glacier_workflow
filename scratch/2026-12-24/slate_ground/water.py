#!/usr/bin/env python3
"""Slate upland water by HRU, mm/yr WY2006-15, and basin outflow parts by month, mm/day; searched values of the trial: water.py RUN_FOLDER"""
import glob, sys, numpy as np, pandas as pd, xarray as xr
run = sys.argv[1]; d = xr.open_dataset([x for x in glob.glob(f"{run}/output/*_day.nc") if "spinup" not in x][0]); t = pd.to_datetime(d.time.values) - pd.Timedelta(hours=12); a = xr.open_dataset(run.rstrip("/") + "_settings/attributes.nc"); A = a.HRUarea.values
print(run, [v for v in d.data_vars])
V = [v for v in ("scalarRainPlusMelt", "scalarSurfaceRunoff", "scalarSoilDrainage", "scalarAquiferBaseflow", "scalarTotalET", "scalarTotalSoilIce", "scalarTotalSoilLiq", "scalarAquiferStorage") if v + "_mean" in d]
k = {v: (1 if "Soil" in v and "Total" in v else 1000 if "Storage" in v else 86400 if "ET" in v else 86400000) for v in V}
f = {v: pd.DataFrame(np.where(np.abs(d[v + "_mean"].isel(dom=0).values) < 1e8, d[v + "_mean"].isel(dom=0).values, np.nan) * k[v], t, d.hruId.values)["2005-10":"2015-09"] for v in V}
print(pd.DataFrame({v[6:]: f[v].mean() * (1 if k[v] < 1001 and "ET" not in v else 365.25) for v in V}).round(0).to_string())
u = d.hruId.values < 10; w = A * u / (A * u).sum()
print(pd.DataFrame({v[6:]: (f[v].fillna(0) @ w).groupby(f[v].index.month).mean() for v in V}).round(2).to_string())
s = xr.open_dataset(run.rstrip("/") + "_settings/trialParams.nc")
for v in s.data_vars:
    x = s[v].values.astype(float); x = np.unique(np.round(x[np.isfinite(x) & (np.abs(x) < 1e9)], 9)); print(" ", v, x[:6])
