#!/usr/bin/env python3
"""Each year's deepest thaw (bottom of the deepest soil layer above 0 C) per HRU from reruns with mLayerTemp, against Coldfoot's 63 cm."""
import os
import sys

import netCDF4 as nc4
import numpy as np
import pandas as pd

from hru_meltout import CASE

cs = nc4.Dataset(os.path.join(CASE, "summa_inputs/coldState.nc"))
for lab in sys.argv[1:]:
    out = os.path.join(CASE, f"mc_added_fc_rerun/sample_{lab}/output")
    f = [x for x in os.listdir(out) if x.endswith("_day.nc") and "spinup" not in x][0]
    d = nc4.Dataset(os.path.join(out, f)); d.set_auto_mask(False)
    t = pd.to_datetime(nc4.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False))
    row = []
    for H in (5, 7):
        k = list(d["hruId"][:]).index(H)
        dz = np.ma.compressed(cs["mLayerDepth"][:, H - 1])
        nS = len(dz)
        bottom = np.cumsum(dz)
        T = d["mLayerTemp"][:, :, k, 0]
        thaw = []
        for i in range(len(t)):
            v = T[i][(T[i] > 100) & (T[i] < 400)][-nS:]
            warm = np.flatnonzero(v > 273.16)
            thaw.append(bottom[warm[-1]] if len(warm) and warm[0] == 0 else 0.0)
        s = pd.Series(thaw, index=t)
        row.append(f"HRU {H}: " + " ".join(f"{s[str(y)].max():.2f}" for y in range(2006, 2012)))
    print(lab, " | ".join(row))
