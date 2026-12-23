#!/usr/bin/env python3
"""Land-domain soil in the soilw and joh75 reruns: temperature at the top and bottom layer (one instant a day), soil ice, runoff shares, glacier melt and area: ground.py RUN_BASE [...]"""
import glob, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, xarray as xr
for base in sys.argv[1:]:
    for l in ("soilw", "joh75"):
        d = xr.open_dataset([x for x in glob.glob(f"runs/{base}_{l}/output/*_day.nc") if "spinup" not in x][0]); t = pd.to_datetime(d.time.values)
        A = d.DOMarea_mean.values[:, :, 0]; w = np.where((A > 0) & (A < 1e10), A, 0); w = w / w.sum(1, keepdims=True)
        T = d.mLayerTemp.values[..., 0]; n = ((T > 200) & (T < 340)).sum(1); I, J = np.indices(n.shape); s0 = n - n.min(0)
        top, bot = [np.where(w > 0, T[I, np.clip(k, 0, T.shape[1] - 1), J] - 273.16, 0) for k in (s0, s0 + 7)]
        B = lambda x: (np.nan_to_num(x) * w).sum(1); mon = lambda x, m: x[np.isin(t.month, m)].mean(); end = t.year >= t.year.max() - 2; beg = t.year <= t.year.min() + 2
        a, b, ice = B(top), B(bot), B(np.where(w > 0, d.scalarTotalSoilIce_mean.values[:, :, 0], 0)); sep = t.month == 9
        g = d.basin__GlacierArea_mean.values.reshape(len(t), -1).sum(1) / 1e6; r = lambda v: np.nanmean(d[v].values.reshape(len(t), -1), 0).mean() * 86400 * 365 * 1000
        print(f"{base.split('/')[0]:21s}{base[-3:]} {l} top JJA {mon(a, [6, 7, 8]):5.1f} DJF {mon(a, [12, 1, 2]):5.1f} | bottom first/last 3 y {b[beg].mean():5.2f} {b[end].mean():5.2f}, coldest HRU {np.where(w.mean(0) > 0, bot[end].mean(0), 99).min():5.2f}"
              f" | soil ice Mar {ice[t.month == 3].mean():4.0f} Sep first/last {ice[sep & beg].mean():4.0f} {ice[sep & end].mean():4.0f} mm | surface/aquifer runoff {r('basin__SurfaceRunoff_mean'):5.0f} {r('basin__AquiferBaseflow_mean'):5.0f} mm | glacier {g[400]:.2f} -> {g[-1]:.2f} km2")
