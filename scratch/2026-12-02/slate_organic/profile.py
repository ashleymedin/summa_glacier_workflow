#!/usr/bin/env python3
"""Soil temperature (C) and liquid water by layer of one HRU on given dates of a slate_stream_kfix rerun.

    profile.py [case:]<rerun>:<label> <hruId> 2010-06-15 2010-08-15 ...
"""
import glob, os, sys
import netCDF4 as nc, numpy as np, pandas as pd
WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
p = sys.argv[1].split(":"); case, run, lab = (["slate_stream_kfix"] + p) if len(p) == 2 else p; H = int(sys.argv[2])
d = nc.Dataset([x for x in glob.glob(f"{WF}/runs/{case}/{run}/sample_{lab}/output/*_day.nc") if "spinup" not in x][0]); d.set_auto_mask(False)
t = pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)).normalize()
k = list(d["hruId"][:]).index(H)
cs = nc.Dataset(f"{WF}/runs/slate_stream_kfix/summa_inputs/coldState.nc")
dz = np.ma.compressed(cs["mLayerDepth"][:, H - 1, 0]); bot = np.cumsum(dz)
print("bottom(m) " + " ".join(f"{b:6.2f}" for b in bot[:9]))
for day in sys.argv[3:]:
    i = np.flatnonzero(t == pd.Timestamp(day))[0]
    T = d["mLayerTemp"][i, :, k, 0]; L = d["mLayerVolFracLiq"][i, :, k, 0]
    ok = (T > 100) & (T < 400); T = T[ok][-len(dz):] - 273.15
    L = L[(L > -1) & (L < 2)][-len(dz):]
    print(f"{day} T  " + " ".join(f"{x:6.1f}" for x in T[:9]))
    print(f"{day} liq" + " ".join(f"{x:6.2f}" for x in L[:9]))
