#!/usr/bin/env python3
"""Snowpack energy budget, Apr 1 to melt-out, per HRU and year, from an energy rerun: surface energy gained (scalarGroundNetNrgFlux),
energy the melt took ((snowfall + start SWE - sublimation) x Lf), and the remainder (cold content and the soil's pull)."""
import os
import sys

import netCDF4 as nc4
import numpy as np
import pandas as pd

from hru_meltout import CASE

LF, LS = 333.7e3, 2.834e6
lab = sys.argv[1] if len(sys.argv) > 1 else "121_energy"
out = os.path.join(CASE, f"mc_added_fc_rerun/sample_{lab}/output")
f = [x for x in os.listdir(out) if x.endswith("_day.nc") and "spinup" not in x][0]
d = nc4.Dataset(os.path.join(out, f)); d.set_auto_mask(False)
t = pd.to_datetime(nc4.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)).normalize()
for H in (5, 7):
    k = list(d["hruId"][:]).index(H)
    g = lambda v: (lambda a: a[:, k, 0] if a.ndim == 3 else a[:, k])(d[v + "_mean"][:])
    m = pd.DataFrame({"swe": g("scalarSWE"), "net": g("scalarGroundNetNrgFlux"), "le": g("scalarLatHeatGround"), "sf": g("scalarSnowfall")}, index=t)
    m = m[~m.index.duplicated()]
    for y in range(2006, 2012):
        w = m[f"{y}-04-01":f"{y}-07-01"]
        end = w.index[(w.swe < 1) & (w.index > w.swe.idxmax())][0]
        w = w[:end]
        gain = w.net.sum() * 86400 / 1e6
        subl = -w["le"].clip(upper=0).sum() * 86400 / LS
        melt = w.swe.iloc[0] + w.sf.sum() * 86400 - subl
        need = melt * LF / 1e6
        print(f"HRU {H} {y} to {end:%m-%d}: surface gain {gain:5.1f} MJ/m2, melt {melt:5.0f} mm = {need:5.1f} MJ/m2, sublimation {subl:4.0f} mm, "
              f"remainder (cold content + soil) {need - gain:5.1f} MJ/m2 = {(need - gain) * 1e6 / (len(w) * 86400):4.1f} W/m2")
