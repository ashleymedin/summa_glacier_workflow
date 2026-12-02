#!/usr/bin/env python3
"""HRU 7 (forest, 435 m) each spring: peak SWE, Apr-May mean ground solar and net longwave, against Coldfoot SNOTEL peak SWE."""
import os
import sys

import netCDF4 as nc4
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from hru_meltout import CASE, snotel_series

H = int(os.environ.get("HRU", 7))
sn = snotel_series("WTEQ") * 25.4
for arg in sys.argv[1:]:
    out = os.path.join(CASE, "mc_added_fc_rerun", f"sample_{arg}", "output")
    f = [x for x in os.listdir(out) if x.endswith("_day.nc") and "spinup" not in x][0]
    with nc4.Dataset(os.path.join(out, f)) as d:
        d.set_auto_mask(False)
        t = pd.to_datetime(nc4.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)).normalize()
        j = list(d["hruId"][:]).index(H)
        g = lambda v: (lambda a: a[:, j, 0] if a.ndim == 3 else a[:, j])(d[f"{v}_mean"][:]) if f"{v}_mean" in d.variables else np.nan
        df = pd.DataFrame({v: g(v) for v in ["scalarSWE", "scalarGroundAbsorbedSolar", "scalarLWNetGround", "scalarSenHeatGround"]}, index=t)
    df = df[~df.index.duplicated()]
    print(arg)
    for y in range(2006, 2012):
        w = df[f"{y}-04-01":f"{y}-05-31"]
        w = w[w.scalarSWE > 1]
        print(f"  {y} peak SWE {df[f'{y}-01-01':f'{y}-06-30'].scalarSWE.max():5.0f} (SNOTEL {sn[f'{y}-01-01':f'{y}-06-30'].max():4.0f})"
              f"  solar {w.scalarGroundAbsorbedSolar.mean():5.1f}  LW {w.scalarLWNetGround.mean():6.1f}  H {w.scalarSenHeatGround.mean():6.1f}")
