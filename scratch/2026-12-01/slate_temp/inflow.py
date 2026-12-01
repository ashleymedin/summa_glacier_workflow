#!/usr/bin/env python3
"""Monthly lateral inflow, its temperature and the reach temperature of each stream HRU, air temperature, against the gauge. <rerun output dir>"""
import glob
import sys

import pandas as pd
import xarray as xr

out = sys.argv[1]
d = xr.open_dataset([f for f in glob.glob(out + "/*_day.nc") if "spinup" not in f][0])
to = xr.open_dataset("data/domain_SlateCreek/observations/calibration/USGS_15564879_daily_temperature.nc")["t_obs"].squeeze().to_series()
to.index = pd.DatetimeIndex(to.index).normalize()
t = pd.DatetimeIndex(d.time.values).normalize()
rows = {}
for g, h in enumerate((3, 7, 11), start=1):  # each GRU's stream HRU, its stream domain second
    s = lambda v: pd.Series(d[v].isel(hru=h, dom=1).values, index=t)
    rows[f"G{g} Tlat"] = s("scalarStreamLatInflowTemp_mean") - 273.15
    rows[f"G{g} Tstr"] = s("scalarStreamTemp_mean") - 273.15
    rows[f"G{g} Qlat"] = s("scalarStreamLatInflow_mean")
rows["air"] = pd.Series(d["airtemp_mean"].isel(hru=10).values, index=t) - 273.15
rows["T_obs"] = to.reindex(t)
df = pd.DataFrame(rows)
df = df[df.index.month.isin(range(5, 11)) & df.T_obs.notna()]
print(df.groupby(df.index.month).mean().round(2).T.to_string())
