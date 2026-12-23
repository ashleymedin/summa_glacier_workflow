#!/usr/bin/env python3
"""Refits only the aquifer bucket and routing delay of a salcha_general_valley rerun, offline, on its daily soil drainage and surface runoff (basin means).

    scratch/2026-12-23/salcha/aquifer_offline.py runs/salcha_general_valley/r16_s43_rerun/sample_427_diag [...]
"""
import glob
import sys

import numpy as np
import pandas as pd
import xarray as xr
from scipy.special import gammainc

a = xr.open_dataset("runs/salcha_general_valley/summa_inputs/attributes.nc")
area = a.HRUarea.values; w = area / area.sum(); m3s = area.sum()
obs = xr.open_dataset("data/domain_SalchaValley/observations/calibration/USGS_15484000_daily_flow.nc").q_obs.to_series()
obs.index = obs.index.normalize() - pd.Timedelta(days=1)


def bucket(dr, tau, n):  # Q = S/tau at S = 20 mm, power n; S in mm, daily, 24 substeps
    s, out = 5., np.empty(len(dr))
    for i, d in enumerate(dr):
        tot = 0.
        for _ in range(24):
            q = min(20 / tau * (s / 20) ** n / 24, s + d / 24); s += d / 24 - q; tot += q
        out[i] = tot
    return out


for run in sys.argv[1:]:
    d = xr.open_dataset([g for g in glob.glob(f"{run}/output/*_day.nc") if "spinup" not in g][0])
    t = pd.to_datetime(d.time.values) - pd.Timedelta(hours=12)
    f = lambda v: np.maximum((d[v].values[:, :, 0] * w).sum(1), 0) * 86400e3
    dr = f("scalarSoilDrainage_mean"); sf = f("scalarSurfaceRunoff_mean")
    o = obs.reindex(t.normalize()).values; ok = np.isfinite(o)
    res = []
    for shape in (2.5,):
        for scale in (1., 2., 4.):  # days
            x = np.arange(61); uh = np.diff(gammainc(shape, x / scale)); uh /= uh.sum()
            for n in (1., 2., 3.):
                for tau in (1., 5., 10., 20., 40., 80., 160., 320.):
                    q = np.convolve(sf + bucket(dr, tau, n), uh)[: len(t)] * m3s / 86400e3
                    r = {"n": n, "tau d": tau, "route d": scale * shape, "NSE": 1 - ((q - o)[ok] ** 2).sum() / ((o[ok] - o[ok].mean()) ** 2).sum()}
                    for m in (1, 2, 3, 7, 9, 11):
                        r[f"m{m}"] = q[(t.month == m) & ok].mean()
                    res.append(r)
    r = pd.DataFrame(res); r["winter err"] = np.abs(np.log(r[["m1", "m2", "m3"]] / [o[(t.month == m) & ok].mean() for m in (1, 2, 3)])).mean(axis=1)
    print(f"\n{run}\nobserved", {m: round(o[(t.month == m) & ok].mean(), 1) for m in (1, 2, 3, 7, 9, 11)})
    print("best NSE\n", r.sort_values("NSE", ascending=False).head(4).round(3).to_string(index=False)); print("best winter\n", r.sort_values("winter err").head(4).round(3).to_string(index=False))
