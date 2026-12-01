#!/usr/bin/env python3
"""Slate's monthly water budget (mm/month, area-weighted land HRUs) of a rerun against the gauge, and HRU 7's precipitation
against SNOTEL 958's, WY2006-2011. <rerun output dir>"""
import glob
import os
import sys

import pandas as pd
import xarray as xr

HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1]
d = xr.open_dataset([f for f in glob.glob(out + "/*_day.nc") if "spinup" not in f][0]).isel(dom=0)
a = xr.open_dataset(out.replace("/output", "_settings/attributes.nc"))
area = dict(zip(a.hruId.values, a.HRUarea.values))
land = [i for i, h in enumerate(d.hruId.values) if a.vegTypeIndex.values[list(a.hruId.values).index(h)] != 16]
w = pd.Series([area[d.hruId.values[i]] for i in land]); w = w / w.sum()
t = pd.DatetimeIndex(d.time.values).normalize()
day = 86400.0
def basin(v, scale=day * 1000):  # kg m-2 s-1 or m s-1 to mm/day (scalar fluxes in SUMMA: precip kg m-2 s-1, runoff m s-1)
    return pd.Series((d[v].isel(hru=land).values * w.values).sum(1) * scale, index=t)
df = pd.DataFrame({"rain": basin("scalarRainfall_mean", day), "snow": basin("scalarSnowfall_mean", day),
                   "ET": -basin("scalarTotalET_mean", day), "runoff": basin("scalarTotalRunoff_mean"), "lateral": basin("scalarSoilBaseflow_mean"), "surface": basin("scalarSurfaceRunoff_mean"),
                   "soil_storage": basin("scalarTotalSoilWat_mean", 1.0), "soil_ice": basin("scalarTotalSoilIce_mean", 1.0),
                   "swe": basin("scalarSWE_mean", 1.0)})
q = xr.open_dataset(os.path.join(HERE, "../../../data/domain_SlateCreek/observations/calibration/USGS_15564879_daily_flow.nc"))["q_obs"].squeeze().to_series()
q.index = pd.DatetimeIndex(q.index).normalize()
df["gauge"] = q.reindex(t) * day * 1000 / float(a.HRUarea.values.sum())  # mm/day over the basin
df = df["2005-10-01":"2011-09-30"]
flux = ["rain", "snow", "ET", "runoff", "surface", "lateral", "gauge"]
m = df[flux].groupby(df.index.month).mean() * 30.4
m[["soil_storage", "soil_ice", "swe"]] = df[["soil_storage", "soil_ice", "swe"]].groupby(df.index.month).mean()
print("basin, mm/month (storage mm)\n", m.round(1).to_string())
print("annual mm:", (df[flux].mean() * 365).round(0).to_dict())
s = pd.read_csv(os.path.join(HERE, "snotel_958_prcp_tavg.csv"), index_col=0, parse_dates=True)
h7 = list(d.hruId.values).index(7)
p7 = pd.Series((d["scalarRainfall_mean"].isel(hru=h7).values + d["scalarSnowfall_mean"].isel(hru=h7).values) * day, index=t)
p = pd.DataFrame({"HRU7": p7, "SNOTEL": s.PRCP.reindex(t)}).dropna()["2005-10-01":"2011-09-30"]
print("precipitation at the SNOTEL, mm/month\n", (p.groupby(p.index.month).mean() * 30.4).round(1).T.to_string())
