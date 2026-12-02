#!/usr/bin/env python3
"""Soil temperature (C), liquid water and ice (when written) by layer of one HRU on given dates of a Slate rerun.

    profile.py [case:]<rerun>:<label> <hruId> 2010-06-15 2010-08-15 ...
"""
import glob, os, sys
import netCDF4 as nc, numpy as np, pandas as pd
WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
p = sys.argv[1].split(":"); case, run, lab = (["slate_stream_kfix"] + p) if len(p) == 2 else p; H = int(sys.argv[2])
d = nc.Dataset([x for x in glob.glob(f"{WF}/runs/{case}/{run}/sample_{lab}/output/*_day.nc") if "spinup" not in x][0]); d.set_auto_mask(False)
t = pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)).normalize()
k = list(d["hruId"][:]).index(H)
cs = nc.Dataset(f"{WF}/runs/{case}/summa_inputs/coldState.nc")
bot = np.cumsum(np.ma.compressed(cs["mLayerDepth"][:, H - 1, 0]))[:8]  # the hydrologic layers; SUMMA adds bedrock below
Tall = d["mLayerTemp"][:, :, k, 0]; ok = (Tall > 100) & (Tall < 400); n = ok.sum(axis=1).min()  # soil and bedrock, on snow-free days
print("bottom(m)  " + " ".join(f"{b:6.2f}" for b in bot))
for day in sys.argv[3:]:
    i = np.flatnonzero(t == pd.Timestamp(day))[0]
    rows = {"T  ": Tall[i][ok[i]][-n:][:8] - 273.15, "liq": d["mLayerVolFracLiq"][i, :, k, 0][ok[i]][-n:][:8]}
    if "mLayerVolFracIce" in d.variables:
        rows["ice"] = d["mLayerVolFracIce"][i, :, k, 0][ok[i]][-n:][:8]
    for name, v in rows.items():
        print(f"{day} {name}" + " ".join(f"{x:6.1f}" if name == "T  " else f"{x:6.2f}" for x in v))
