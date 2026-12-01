#!/usr/bin/env python3
"""Lemon Creek's spring heat budget at the gauge, by half month from April to June over the gauge's years (2018 on): each GRU's
routed runoff and its temperature, the mix the gauge reach would carry with no heat gained on the reaches, the reach temperatures
from mizuRoute, and each reach column's energy balance, snow and depth.

    python scratch/2026-12-01/lemon_temp/spring.py RUN_OUTPUT
"""
import glob
import os
import sys

import netCDF4 as nc
import numpy as np
import pandas as pd
import xarray as xr

out = sys.argv[1]
times = lambda d: pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))
f = lambda x: np.ma.filled(np.asarray(x, float) if not np.ma.isMaskedArray(x) else x.astype(float), np.nan)
h = nc.Dataset([p for p in glob.glob(f"{out}/*_timestep.nc") if "spinup" not in p][0])
d = nc.Dataset([p for p in glob.glob(f"{out}/*_day.nc") if "spinup" not in p][0])
th, td = times(h), times(d)
seg, up = np.asarray(h["seg"][:]), np.asarray(h["upArea"][:])
cols = {}
for j, s in enumerate(seg):
    cols[f"Tseg{s}"] = pd.Series(f(h["T_reach"][:, j]) - 273.15, index=th).resample("D").mean()
    cols[f"Qseg{s}"] = pd.Series(f(h["Q_reach"][:, j, 0]), index=th).resample("D").mean()
area = {}
with nc.Dataset(os.path.dirname(os.path.abspath(out)) + "_settings/attributes.nc") as a:
    hg, ha = np.asarray(a["hru2gruId"][:]).astype(int), np.asarray(a["HRUarea"][:], float)
for g in range(d.dimensions["gru"].size):
    A = ha[hg == g + 1].sum()
    cols[f"G{g+1} Qlat"] = pd.Series(f(d["averageRoutedRunoff_mean"][:, g]) * A, index=td)
    cols[f"G{g+1} Tlat"] = pd.Series(f(d["averageRoutedRunoffTemp_mean"][:, g]) - 273.15, index=td)
dom, hid = np.asarray(d["domType"][:]), np.asarray(d["hruId"][:]).astype(int)
for hh, k in zip(*np.nonzero(dom == 6)):
    n = f"R{hg[hh]}"
    for v, lab, sc, off in (("scalarStreamTemp_mean", "Tcol", 1, -273.15), ("scalarStreamDepth_mean", "depth m", 1, 0), ("scalarStreamVelocity_mean", "vel", 1, 0),
                            ("scalarNetRadiation_mean", "Rnet", 1, 0), ("scalarSenHeatGround_mean", "H", 1, 0), ("scalarLatHeatGround_mean", "LE", 1, 0),
                            ("scalarGroundNetNrgFlux_mean", "G", 1, 0), ("scalarSnowDepth_mean", "snow m", 1, 0), ("DOMarea_mean", "area m2", 1, 0), ("scalarStreamWetFrac_mean", "wetFrac", 1, 0)):
        if v in d.variables:
            cols[f"{n} {lab}"] = pd.Series(f(d[v][:, hh, k]) * sc + off, index=td)
df = pd.DataFrame(cols)
# the gauge reach's water with no heat gained on the reaches: its upstream reaches and its own GRU's runoff mixed
g3 = int(np.argmax(up)); s3 = seg[g3]
ups = [s for s in seg if s != s3]
qin = sum(df[f"Qseg{s}"] for s in ups) + df["G3 Qlat"]
df["mix at gauge"] = (sum(df[f"Qseg{s}"] * df[f"Tseg{s}"] for s in ups) + df["G3 Qlat"] * df["G3 Tlat"]) / qin
obs = xr.open_dataset("data/domain_LemonCreek_grus/observations/calibration/USGS_15052000_daily_temperature.nc")["t_obs"].to_series().dropna()
obs.index = obs.index.normalize()
df["obs T"] = obs.reindex(df.index)
df = df[(df.index >= "2018-01-01") & (df.index.month.isin([3, 4, 5, 6, 7]))]
key = df.index.month.astype(str).str.zfill(2) + np.where(df.index.day <= 15, "a", "b")
pd.set_option("display.width", 250)
print(df.groupby(key).mean().round(2).T.to_string())
