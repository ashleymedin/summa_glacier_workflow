#!/usr/bin/env python3
"""Basin flow parts of a slate_stream_kfix rerun over a window (mm/d, area-weighted): rain, surface runoff, soil lateral (scalarSoilBaseflow), aquifer.

    flowparts.py [case:]<rerun>:<label> 2010-06-25 2010-07-20
"""
import glob, os, sys
import netCDF4 as nc, numpy as np, pandas as pd
WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
p = sys.argv[1].split(":"); case, run, lab = (["slate_stream_kfix"] + p) if len(p) == 2 else p
out = f"{WF}/runs/{case}/{run}/sample_{lab}/output"
d = nc.Dataset([x for x in glob.glob(f"{out}/*_day.nc") if "spinup" not in x][0]); d.set_auto_mask(False)
t = pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)).normalize()
a = nc.Dataset(f"{WF}/runs/slate_stream_kfix/summa_inputs/attributes.nc")
area = dict(zip(a["hruId"][:], a["HRUarea"][:]))
ids = list(d["hruId"][:]); w = np.array([area[i] for i in ids]); w = w / w.sum()
ms = 86400 * 1000
def hru(v):
    x = np.where(np.abs(d[v][:, :, 0]) > 1e10, 0, d[v][:, :, 0])
    return pd.Series((x * w).sum(axis=1), index=t)
df = pd.DataFrame({"rain": hru("scalarRainfall_mean") * 86400, "surf": hru("scalarSurfaceRunoff_mean") * ms,
                   "soilLat": hru("scalarSoilBaseflow_mean") * ms,
                   "aquifer": pd.Series(np.average(d["basin__AquiferBaseflow_mean"][:], axis=1, weights=[49.5, 104.6, 33.1]) * ms, index=t)})
print(df[sys.argv[2]:sys.argv[3]].round(2).to_string())
