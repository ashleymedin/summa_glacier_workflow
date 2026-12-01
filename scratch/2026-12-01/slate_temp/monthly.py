#!/usr/bin/env python3
"""Monthly mean simulated vs gauged water temperature and discharge at Slate's gauge reach, for rerun folders.

    monthly.py <rerun output dir> [...]
"""
import glob
import sys

import numpy as np
import pandas as pd
import xarray as xr

OBS = "data/domain_SlateCreek/observations/calibration/USGS_15564879_daily_{}.nc"


def obs(kind, var):
    d = xr.open_dataset(OBS.format(kind))
    s = d[var].squeeze().to_series()
    s.index = pd.DatetimeIndex(s.index).normalize()
    return s


def sim(out):
    d = xr.open_dataset(glob.glob(f"{out}/*rank0001_sample000001_timestep.nc")[0])
    t = d["T_reach"].sel(seg=3).to_series().resample("D").mean()
    q = d["Q_reach"].sel(seg=3).squeeze("method", drop=True).to_series().resample("D").mean()
    return t, q


to, qo = obs("temperature", "t_obs"), obs("flow", "q_obs")
for out in sys.argv[1:]:
    t, q = sim(out)
    t = t - 273.15 if t.mean() > 200 else t
    df = pd.DataFrame({"t": t, "to": to, "q": q, "qo": qo}).dropna(subset=["t"])
    m = df.dropna(subset=["to"]).groupby(df.dropna(subset=["to"]).index.month)
    print(out)
    print(pd.DataFrame({"n": m.size(), "T_obs": m.to.mean(), "T_sim": m.t.mean(), "bias": m.t.mean() - m.to.mean(),
                        "rmse": m.apply(lambda g: np.sqrt(((g.t - g.to) ** 2).mean())),
                        "Q_obs": m.qo.mean(), "Q_sim": m.q.mean()}).round(2).to_string())
    e = df.dropna(subset=["to"])
    print("RMSE all", round(float(np.sqrt(((e.t - e.to) ** 2).mean())), 2), "corr", round(float(e.t.corr(e.to)), 2))
