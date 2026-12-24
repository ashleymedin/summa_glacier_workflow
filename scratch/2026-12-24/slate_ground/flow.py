#!/usr/bin/env python3
"""Slate Creek at the gauge by month, m3/s, model against gauge WY2006-15, with basin aquifer storage and outflow where written: flow.py RUN_FOLDER[...]"""
import glob, sys, numpy as np, pandas as pd, xarray as xr
o = xr.open_dataset("data/domain_SlateCreek/observations/calibration/USGS_15564879_daily_flow.nc"); v = [k for k in o.data_vars if o[k].dtype.kind == "f"][0]; q = pd.Series(np.ravel(o[v].values), pd.to_datetime(o.time.values)).resample("D").mean(); q = q.where(q >= 0)
print("gauge", o[v].attrs.get("units"), q.notna().sum(), "days; months with data:", q["2005-10":"2015-09"].groupby(q["2005-10":"2015-09"].index.month).count().to_dict())
area = xr.open_dataset("runs/slate_added/summa_inputs/attributes.nc").HRUarea.values.sum()
out = {}
for run in sys.argv[1:]:
    f = [x for x in glob.glob(f"{run}/output/*_timestep.nc") if "spinup" not in x]; f = f or [x for x in glob.glob(f"{run}/output/*_day.nc") if "spinup" not in x]
    d = xr.open_dataset(f[0]); r = d.averageRoutedRunoff; a = xr.open_dataset(glob.glob(run.rstrip("/") + "_settings/attributes.nc")[0]) if glob.glob(run.rstrip("/") + "_settings/attributes.nc") else xr.open_dataset("runs/slate_added/summa_inputs/attributes.nc")
    w = pd.Series(a.HRUarea.values).groupby(a.hru2gruId.values).sum().values; m = pd.Series(r.values.reshape(len(d.time), -1) @ w, pd.to_datetime(d.time.values)).resample("D").mean()
    x = pd.concat([m, q], axis=1).dropna()["2005-10":"2015-09"]; g = x.groupby(x.index.month).mean(); out["gauge"] = g[1]; out[run.split("sample_")[-1]] = g[0]
    e = x[0] - x[1]; print(run.split("sample_")[-1], "NSE", round(1 - (e**2).sum() / ((x[1] - x[1].mean())**2).sum(), 2), "volume", round(x[0].sum() / x[1].sum(), 2))
print(pd.DataFrame(out).round(2).to_string())
