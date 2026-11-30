#!/usr/bin/env python3
"""Snow depth and bulk density at Slate Creek's HRU 7 in the default run's layers (slate_stream/default_routed), against
Coldfoot SNOTEL's snow depth and SWE, by month, WY2006-11."""
import os
import sys

import netCDF4 as nc4
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slate_default import HERE  # noqa: E402
from snotel_compare import HRU, day_file, snotel  # noqa: E402

with nc4.Dataset(day_file(os.path.join(HERE, "slate_stream", "default_routed"))) as d:
    d.set_auto_mask(False)
    t = pd.to_datetime(nc4.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)).normalize()
    h = list(d["hruId"][:]).index(HRU)
    z, dz = d["mLayerHeight"][:, 1:, h, 0], d["mLayerDepth"][:, :, h, 0]
    ice, liq = d["mLayerVolFracIce"][:, :, h, 0], d["mLayerVolFracLiq"][:, :, h, 0] if "mLayerVolFracLiq" in d.variables else 0 * dz
snow = (z < 0) & (z > -1e3)
depth = np.where(snow, dz, 0).sum(1)
swe = np.where(snow, dz * (ice * 917 + liq * 1000), 0).sum(1)
m = pd.DataFrame({"depth_cm": depth * 100, "swe_mm": swe, "density": np.where(depth > 0.02, swe / np.maximum(depth, 1e-6), np.nan)}, index=t)
o = snotel()
o = pd.DataFrame({"depth_cm": o["SNWD"] / 10, "swe_mm": o["WTEQ"]})
o["density"] = np.where(o.depth_cm > 2, o.swe_mm / (o.depth_cm / 100), np.nan)
k = slice("2005-10-01", "2011-09-30")
mo, oo = o[k], m[k]
months = [10, 11, 12, 1, 2, 3, 4, 5]
tab = pd.concat({"snotel": oo.groupby(oo.index.month).mean() if False else mo.groupby(mo.index.month).mean(),
                 "model": oo.groupby(oo.index.month).mean()}, axis=1).loc[months]
print(tab.round(0).T.to_string())
