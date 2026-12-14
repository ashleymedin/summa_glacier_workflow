#!/usr/bin/env python3
"""Slate added stage-2 pick: basin runoff split (surface, soil drainage, aquifer baseflow) by month and at the largest Aug-Nov gauge peaks, mm/d."""
import glob, netCDF4 as n, numpy as np, pandas as pd
R = "../../runs/slate_added_stream/"
a = n.Dataset(R + "summa_inputs/attributes.nc"); ga = pd.Series(a["HRUarea"][:]).groupby(np.asarray(a["hru2gruId"][:])).sum()
f = [x for x in glob.glob(R + "stage2_r15_rerun/sample_1_inflow/output/*_day.nc") if "spinup" not in x][0]; d = n.Dataset(f)
t = pd.DatetimeIndex(pd.to_datetime(list(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True)))).normalize()
w = ga.reindex(d["gruId"][:]).values; w = w / w.sum()
V = {k: f"basin__{k}_mean" for k in ["SurfaceRunoff", "SoilDrainage", "AquiferBaseflow", "TotalRunoff"]}
df = pd.DataFrame({k: np.ma.filled(d[v][:].astype(float), np.nan) @ w * 86400e3 for k, v in V.items()}, index=t)
rain = np.ma.filled(d["scalarRainfall_mean"][:].astype(float), np.nan); rain = np.nansum(rain, axis=2)
ha = a["HRUarea"][:]; df["rain"] = rain @ (ha / ha.sum()) * 86400
df = df[(df.index >= "2005-10-01") & (df.index < "2015-10-01")]
print("monthly mean mm/d"); print(df.groupby(df.index.month).mean().loc[[5, 6, 7, 8, 9, 10]].round(2).to_string())
for t0 in ["2015-08-28", "2012-09-08", "2012-09-01", "2010-08-12", "2014-09-03", "2009-09-03"]:
    t0 = pd.Timestamp(t0); print(f"\n{t0:%Y-%m-%d}"); print(df[t0 - pd.Timedelta("4D"):t0 + pd.Timedelta("3D")].round(2).to_string())
h = n.Dataset([x for x in glob.glob(R + "stage2_r15_rerun/sample_1_inflow/output/*_timestep.nc") if "spinup" not in x][0])
th = pd.DatetimeIndex(pd.to_datetime(list(n.num2date(h["time"][:], h["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))))
wh = ga.reindex(h["gruId"][:]).values; A = ga.sum()
rr = pd.Series(np.ma.filled(h["averageRoutedRunoff"][:].astype(float), np.nan) @ (wh / wh.sum()) * 86400e3, index=th).resample("D").mean()
q = pd.Series(np.ma.filled(h["Q_reach"][:, 2, 0].astype(float), np.nan) * 86400e3 / A, index=th).resample("D").mean()  # gauge_reach 3 (index 2)
print("\nhillslope runoff (total), after gamma routing, at the gauge reach (mm/d)")
for t0 in ["2015-08-28", "2012-09-08", "2009-09-03"]:
    t0 = pd.Timestamp(t0); s = slice(t0 - pd.Timedelta("4D"), t0 + pd.Timedelta("4D"))
    print(pd.DataFrame({"total": df.TotalRunoff[s], "gamma-routed": rr[s], "gauge reach": q[s]}).round(2).to_string())
