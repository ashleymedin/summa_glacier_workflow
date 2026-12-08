#!/usr/bin/env python3
"""Autumn low flow of Wolverine's paper-1 trials: r11 466 (upland snowfall multiplier) against r12 457 (upland rain and snow
under one precipMultip), and their upland multipliers. Lower half of the gauge's 15 Sep - 30 Nov days, WY2006 on (m3 s-1).

    autumn_r11_r12.py
"""
import glob
import netCDF4 as nc, numpy as np, pandas as pd

R = "/Users/amedin/Research/SummaSundials/summa_glacier_workflow/runs/wolverine_added_10b"
when = lambda ds: pd.to_datetime(nc.num2date(ds["time"][:], ds["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))
o = nc.Dataset("/Users/amedin/Research/SummaSundials/summa_glacier_workflow/data/domain_Wolverine/observations/calibration/USGS_15236900_daily_flow.nc")
ob = pd.Series(np.ma.filled(o["q_obs"][:].astype(float), np.nan), index=when(o).normalize()).groupby(level=0).mean()
for lab, run in (("r11 466", "calibration_r11_rerun/sample_466"), ("r12 457", "calibration_r12_rerun/sample_457")):
    d = nc.Dataset(glob.glob(f"{R}/{run}/output/*sample000001_day.nc")[0])
    t = when(d).normalize()
    area = float(np.ma.filled(d["DOMarea_mean"][-1], 0).clip(0).sum())
    s = lambda v: pd.Series(np.ma.filled(d[v][:, 0], np.nan) * area, index=t).groupby(level=0).mean() if v in d.variables else None
    ts = nc.Dataset(glob.glob(f"{R}/{run}/output/*sample000001_timestep.nc")[0])
    q = pd.Series(np.ma.filled(ts["averageRoutedRunoff"][:, 0], np.nan) * area, index=when(ts)).resample("D").mean()
    df = pd.DataFrame({"obs": ob, "model": q, "base": s("basin__AquiferBaseflow_mean")}).dropna(subset=["obs", "model"])
    df = df[df.index >= "2005-10-01"]
    a = df[((df.index.month == 9) & (df.index.day >= 15)) | df.index.month.isin([10, 11])]
    low = a[a.obs <= a.obs.median()]
    p = nc.Dataset(glob.glob(f"{R}/{run}_settings/trialParams.nc")[0])
    mult = {v: round(float(np.ma.filled(p[v][:], np.nan).ravel()[0]), 2) for v in p.variables if "PrecipMultip" in v or v.startswith("precipMultip")}
    print(f"{lab}: autumn mean obs {a.obs.mean():.2f} model {a.model.mean():.2f}; low half obs {low.obs.mean():.2f} model {low.model.mean():.2f}"
          + (f" baseflow {low.base.mean():.2f}" if low.base is not None and low.base.notna().any() else "") + f" (x{low.model.mean() / low.obs.mean():.1f})")
    print("   ", {k: v for k, v in mult.items() if np.isfinite(v)})
