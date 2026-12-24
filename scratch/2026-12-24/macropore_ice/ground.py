#!/usr/bin/env python3
"""Slate reruns: yearly mean base-layer (3.25 m centre 3.25) temperature by HRU, first and last three water years, against the ESA CCI map there: ground.py RUN ..."""
import glob, os, sys, numpy as np, pandas as pd, netCDF4 as nc
W = os.path.abspath(__file__).rsplit("/scratch/", 1)[0]
for r in sys.argv[1:]:
    f = lambda s: [x for x in glob.glob(f"{r}/output/*{s}.nc") if "spinup" not in x][0]
    d = nc.Dataset(f("_day"))
    if "mLayerTemp" not in d.variables: d = nc.Dataset(f("_timestep"))
    k = max(1, d.dimensions["time"].size // 3652); t = pd.to_datetime(nc.num2date(d["time"][::k], d["time"].units, only_use_cftime_datetimes=False)); wy = t.year + (t.month > 9)
    T = np.ma.filled(d["mLayerTemp"][::k, :, :9, 0], np.nan); T[(T < 100) | (T > 400)] = np.nan; n = np.isfinite(T).sum(1); y = pd.DataFrame(T[np.arange(len(T))[:, None], n - 1, np.arange(9)] - 273.16).groupby(wy).mean()
    v = "Valley" if "_v_" in r else ""; m = pd.read_csv(f"{W}/data/domain_SlateCreek{v}/attributes/permafrost/hru_permafrost.csv"); m = m["T2m"] + (m["T5m"] - m["T2m"]) * 1.25 / 3
    print(f"{r.split('runs/')[-1].split('/')[0]} {r.split('sample_')[-1]:16s} WY06-08 {y.iloc[:3].mean().round(1).tolist()}  WY13-15 {y.iloc[-3:].mean().round(1).tolist()}  map {m.round(1).tolist()}")
