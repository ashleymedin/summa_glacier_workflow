#!/usr/bin/env python3
"""Slate reruns of slate_stream_kfix: six-year scores, Jul-Sep discharge KGE, and each year's deepest thaw in HRUs 5 and 7.

    org_scores.py [case:]rerun:label ...   e.g. mc_kfix_rerun:160 mc_kfix_rerun:160_org0.25
"""
import os
import sys

import netCDF4 as nc4
import numpy as np
import pandas as pd

WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, WF)
from plot_slate_runs import aligned, kge, rmse


def thaw(case, run, lab):
    """Each year's deepest thaw (m): bottom of the deepest soil layer above 0 C, continuous from the surface, HRUs 5 and 7."""
    cs = nc4.Dataset(os.path.join(WF, "runs", case, "summa_inputs/coldState.nc"))
    out = os.path.join(WF, "runs", case, run, f"sample_{lab}", "output")
    f = [x for x in os.listdir(out) if x.endswith("_day.nc") and "spinup" not in x][0]
    d = nc4.Dataset(os.path.join(out, f)); d.set_auto_mask(False)
    if "mLayerTemp" not in d.variables:
        return ""
    t = pd.to_datetime(nc4.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False))
    row = []
    for H in (5, 7):
        k = list(d["hruId"][:]).index(H)
        bottom = np.cumsum(np.ma.compressed(cs["mLayerDepth"][:, H - 1, 0]))
        T = d["mLayerTemp"][:, :, k, 0]
        valid = (T > 100) & (T < 400)
        n_soil = valid.sum(axis=1).min()  # the snow-free days hold the soil and the bedrock SUMMA adds below it
        bottom = np.concatenate([bottom, np.full(n_soil - len(bottom), np.inf)])[:n_soil]  # thaw into bedrock shows as inf
        depth = []
        for i in range(len(t)):
            v = T[i][valid[i]][-n_soil:]
            cold = np.flatnonzero(v <= 273.16)
            depth.append(0.0 if v[0] <= 273.16 else bottom[(cold[0] if len(cold) else len(v)) - 1])
        s = pd.Series(depth, index=t)
        row.append(f"{H}:" + ",".join(f"{s[str(y)].max():.2f}" for y in range(2006, 2012)))
    return " ".join(row)


print(f"{'run':32s} {'Q KGE':>6s} {'May-Jun':>7s} {'Jul-Sep':>7s} {'SWE':>6s} {'SCA':>6s} {'T RMSE':>6s}  max thaw (m) per year")
for arg in sys.argv[1:]:
    parts = arg.split(":")
    case, run, lab = (["slate_stream_kfix"] + parts) if len(parts) == 2 else parts
    a = {k: v["2005-10-01":"2011-12-31"].dropna() for k, v in aligned(case, run, lab).items()}
    q = a["discharge"]
    mj, js = q[q.index.month.isin([5, 6])], q[q.index.month.isin([7, 8, 9])]
    print(f"{arg:32s} {kge(q):6.3f} {kge(mj):7.3f} {kge(js):7.3f} {kge(a['snotel_swe']):6.3f} {rmse(a['modis_sca']):6.3f} "
          f"{rmse(a['stream_temperature']):6.2f}  {thaw(case, run, lab)}")
