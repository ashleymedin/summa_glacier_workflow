#!/usr/bin/env python3
"""Apr-May snow energy terms (days with snow on the ground) per HRU from an energy rerun: forest (1, 4, 7) against tundra."""
import os
import sys

import netCDF4 as nc4
import numpy as np
import pandas as pd

WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
out = os.path.join(WF, "runs/slate_stream_short", sys.argv[1] if len(sys.argv) > 1 else "mc_added_fc_rerun/sample_121_energy", "output")
f = [x for x in os.listdir(out) if x.endswith("_day.nc") and "spinup" not in x][0]
V = ["scalarLAI", "scalarSAI", "SWRadAtm", "scalarCanopyAbsorbedSolar", "scalarGroundAbsorbedSolar", "scalarSnowAlbedo", "scalarLWNetGround",
     "scalarSenHeatGround", "scalarLatHeatGround", "scalarGroundNetNrgFlux", "airtemp", "scalarCanopyIce", "scalarSWE"]
with nc4.Dataset(os.path.join(out, f)) as d:
    d.set_auto_mask(False)
    t = pd.to_datetime(nc4.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)).normalize()
    hru = d["hruId"][:]
    data = {v: (lambda a: a[:, :, 0] if a.ndim == 3 else a)(d[f"{v}_mean"][:]) for v in V if f"{v}_mean" in d.variables}
rows = []
for j, h in enumerate(hru):
    if h > 9:
        continue
    df = pd.DataFrame({v: a[:, j] for v, a in data.items()}, index=t)
    df = df[~df.index.duplicated()]
    w = df[(df.index.month.isin([4, 5])) & (df.scalarSWE > 1)]
    r = w.mean()
    r["airtemp"] -= 273.15
    r["days"] = len(w)
    rows.append(r.rename(h))
print(pd.DataFrame(rows).round(2).to_string())
