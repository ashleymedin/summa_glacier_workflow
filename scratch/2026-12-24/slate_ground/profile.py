#!/usr/bin/env python3
"""Slate upland soil by HRU and layer through a rerun with hourly layer output: annual mean, coldest and warmest month, yearly heat (MJ/m2) conducted and carried by water through each interface, late-September liquid and ice: profile.py RUN_FOLDER"""
import glob, sys, numpy as np, pandas as pd, xarray as xr
run = sys.argv[1]; g = lambda s: [x for x in glob.glob(f"{run}/output/*{s}.nc") if "spinup" not in x][0]
H = xr.open_dataset(g("_timestep")).isel(dom=0, time=slice(None, None, 6)); t = pd.to_datetime(H.time.values); wy = t.year + (t.month > 9)
print(run, list(H.data_vars), t[0], t[-1])
ld = lambda v: H[v].values if v in H else None
T, C, A, L, I = (ld(v) for v in ("mLayerTemp", "iLayerConductiveFlux", "iLayerAdvectiveFlux", "mLayerVolFracLiq", "mLayerVolFracIce"))
def soil(x, i, m):
    x = x[:, :, i] if H.mLayerTemp.dims[1] != "hru" else x[:, i]; x = np.where(np.abs(x) < 9000, x, np.nan); n = np.isfinite(x).sum(1)
    return x[np.arange(len(x))[:, None], np.maximum(n, m)[:, None] - m + np.arange(m)]
for i, h in enumerate(H.hruId.values):
    if h > 9: continue
    x = pd.DataFrame(soil(T, i, 8) - 273.16, t); y = x.groupby(wy).mean(); mo = x.groupby(t.month).mean(); c = pd.DataFrame(soil(C, i, 9), t).mean() * 31.56; a = pd.DataFrame(soil(A, i, 9), t).mean() * 31.56; l = pd.DataFrame(soil(L, i, 8), t)
    print(f"\nHRU {h}  mean T by layer 1cm..3.25m", x.mean().round(1).tolist(), "\n  3.25 m by year", y[7].round(1).tolist(), "\n  coldest month", mo.min().round(1).tolist(), "\n  warmest month", mo.max().round(1).tolist())
    print("  conducted down", c.round(0).tolist(), "\n  by water down ", a.round(0).tolist(), "\n  liquid Mar", l[t.month == 3].mean().round(2).tolist(), "Sep", l[t.month == 9].mean().round(2).tolist())
