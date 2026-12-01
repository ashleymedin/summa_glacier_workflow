#!/usr/bin/env python3
"""Lemon Creek's mean annual cycle over the gauge's temperature years (2018 on): observed and modelled water temperature at the gauge,
each reach's, the lake's, and the runoff each GRU hands its reach (glacier, surface, aquifer), monthly.

    python scratch/2026-12-01/lemon_temp/cycle.py RUN_OUTPUT
"""
import glob
import sys

import netCDF4 as nc
import numpy as np
import pandas as pd
import xarray as xr

out = sys.argv[1]
obs = xr.open_dataset("data/domain_LemonCreek_grus/observations/calibration/USGS_15052000_daily_temperature.nc")["t_obs"].to_series().dropna()
h = nc.Dataset([f for f in glob.glob(f"{out}/*_timestep.nc") if "spinup" not in f][0])
t = pd.to_datetime(nc.num2date(h["time"][:], h["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))
up = np.asarray(h["upArea"][:]); seg = np.asarray(h["seg"][:])
T = pd.DataFrame(np.ma.filled(h["T_reach"][:].astype(float), np.nan) - 273.15, index=t, columns=[f"T seg{s} ({a/1e6:.1f} km2)" for s, a in zip(seg, up)])
Q = pd.DataFrame(np.ma.filled(h["Q_reach"][:, :, 0].astype(float), np.nan), index=t, columns=[f"Q seg{s}" for s in seg])
d = nc.Dataset([f for f in glob.glob(f"{out}/*_day.nc") if "spinup" not in f][0])
td = pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))
dom = np.asarray(d["domType"][:])
day = {}
hid = np.asarray(d["hruId"][:]).astype(int)
for hh, k in zip(*np.nonzero(dom == 5)):
    Tw = np.ma.filled(d["scalarStreamTemp_mean"][:, hh, k], np.nan)
    if np.nanmax(Tw) < 0:  # an empty slot
        continue
    A = np.ma.filled(d["DOMarea_mean"][:, hh, k], np.nan)
    day[f"lake HRU{hid[hh]}.{k+1} T"] = np.where(A > 0, Tw - 273.15, np.nan)  # a closed lake has no water temperature
    day[f"lake HRU{hid[hh]}.{k+1} area km2"] = A / 1e6
    day[f"lake HRU{hid[hh]}.{k+1} ice m"] = np.ma.filled(d["scalarLakeIceThick_mean"][:, hh, k], np.nan)
for g in range(d.dimensions["gru"].size):
    for v, n in (("glacierRoutedRunoff_mean", "glac"), ("basin__SurfaceRunoff_mean", "surf"), ("basin__AquiferBaseflow_mean", "aqf")):
        day[f"G{g+1} {n} mm/d"] = np.ma.filled(d[v][:, g], np.nan) * 86400e3
day = pd.DataFrame(day, index=td)
sel = lambda x: x[(x.index >= "2018-01-01")]
m = pd.concat([sel(obs).groupby(sel(obs).index.month).mean().rename("obs T"),
               sel(T).groupby(sel(T).index.month).mean(), sel(Q).groupby(sel(Q).index.month).mean(),
               sel(day).groupby(sel(day).index.month).mean()], axis=1)
pd.set_option("display.width", 250)
print(m.round(2).T.to_string())
