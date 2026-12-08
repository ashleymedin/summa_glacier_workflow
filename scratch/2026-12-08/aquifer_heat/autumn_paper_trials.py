#!/usr/bin/env python3
"""Autumn low flow of the paper-1 trials, round 11 (upland snowfall multiplier) against round 12 (upland rain and snow under one
precipMultip): the lower half of the gauge's 15 Sep - 30 Nov days, WY2006 on, model against gauge (m3 s-1), and each trial's
upland multipliers from its rerun config.

    autumn_paper_trials.py
"""
import glob, re
import netCDF4 as nc, numpy as np, pandas as pd

W = "/Users/amedin/Research/SummaSundials/summa_glacier_workflow"
OBS = {"wolverine": "domain_Wolverine/observations/calibration/USGS_15236900_daily_flow.nc",
       "gulkana": "domain_Gulkana/observations/calibration/USGS_15478040_daily_flow.nc"}
TRIALS = [("wolverine", "wolverine_added_10b", "calibration_r11_rerun/sample_466", "r11"), ("wolverine", "wolverine_added_10b", "calibration_r12_rerun/sample_457", "r12"),
          ("wolverine", "wolverine_general", "calibration_r11_rerun/sample_475", "r11"), ("wolverine", "wolverine_general", "calibration_r12_rerun/sample_443", "r12"),
          ("gulkana", "gulkana_added_10b", "calibration_r12_s43_rerun/sample_444", "r12"),
          ("gulkana", "gulkana_general", "calibration_r11_rerun/sample_471", "r11"), ("gulkana", "gulkana_general", "calibration_r12_s43_rerun/sample_457", "r12")]
when = lambda ds: pd.to_datetime(nc.num2date(ds["time"][:], ds["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))
for basin, case, run, rnd in TRIALS:
    o = nc.Dataset(glob.glob(f"{W}/data/{OBS[basin]}")[0])
    ob = pd.Series(np.ma.filled(o["q_obs"][:].astype(float), np.nan), index=when(o).normalize()).groupby(level=0).mean()
    out = f"{W}/runs/{case}/{run}/output"
    d = nc.Dataset(glob.glob(f"{out}/*sample000001_day.nc")[0])
    area = float(np.ma.filled(d["DOMarea_mean"][-1], 0).clip(0).sum())
    ts = nc.Dataset(glob.glob(f"{out}/*sample000001_timestep.nc")[0])
    q = pd.Series(np.ma.filled(ts["averageRoutedRunoff"][:, 0], np.nan) * area, index=when(ts)).resample("D").mean()
    base = pd.Series(np.ma.filled(d["basin__AquiferBaseflow_mean"][:, 0], np.nan) * area, index=when(d).normalize()).groupby(level=0).mean()
    df = pd.DataFrame({"obs": ob, "model": q, "base": base}).dropna(subset=["obs", "model"])
    df = df[df.index >= "2005-10-01"]
    a = df[((df.index.month == 9) & (df.index.day >= 15)) | df.index.month.isin([10, 11])]
    low = a[a.obs <= a.obs.median()]
    cfg = open(f"{W}/runs/{case}/{run}/config.toml").read()
    mult = {m.group(1): round(float(m.group(2)), 2) for m in re.finditer(r'"((?:frozenP|p)recipMultip@upland)" = \{ lower = ([0-9.eE+-]+)', cfg)}
    print(f"{case:20s} {rnd} {run.split('/')[-1]:11s} {mult}  days {len(low):4d}  low half model {low.model.mean():.2f} / gauge {low.obs.mean():.2f}"
          f" = x{low.model.mean() / low.obs.mean():.1f}, baseflow {low.base.mean():.2f}")
