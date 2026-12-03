#!/usr/bin/env python3
"""Infiltration on Slate's land HRUs by half-month, mean over 2006-2011 (frozen area, infiltration area, surface runoff share of rain
plus melt), and the gauge's flow against each run's.

    infil.py <case>:<rerun>:<sample suffix> ...
"""
import os, sys
import netCDF4 as nc, numpy as np, pandas as pd
WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, WF)
from plot_slate_runs import aligned, kge
LAND = [1, 2, 3, 4, 5, 6, 7, 8, 9]
HM = ["05a", "05b", "06a", "06b", "07a", "07b", "08a", "08b", "09a"]
pd.set_option("display.width", 220)
flows = {}
for arg in sys.argv[1:]:
    case, run, lab = arg.split(":")
    d = nc.Dataset(f"{WF}/runs/{case}/{run}/sample_{lab}/output/{case}_rank0001_sample000001_day.nc")
    t = pd.DatetimeIndex(pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False,
                                                    only_use_python_datetimes=True))).normalize()
    ix = [list(d["hruId"][:]).index(h) for h in LAND]
    keep = (t.year >= 2006) & (t.year <= 2011)
    hm = np.array([f"{i.month:02d}{'a' if i.day <= 15 else 'b'}" for i in t])
    g = lambda v: np.ma.filled(d[v + "_mean"][:, :, 0].astype(float), np.nan)[:, ix]
    if "scalarFrozenArea_mean" in d.variables:
        fa, ia, sr, rpm = g("scalarFrozenArea"), g("scalarInfilArea"), g("scalarSurfaceRunoff"), g("scalarRainPlusMelt")
        rows = []
        for h in HM:
            m = keep & (hm == h)
            rows.append({"hm": h, **{f"frz{hh}": np.nanmean(fa[m, j]) for j, hh in enumerate(LAND) if hh in (1, 2, 3)},
                         **{f"inf{hh}": np.nanmean(ia[m, j]) for j, hh in enumerate(LAND) if hh in (1, 2, 3)},
                         "runoff/input": np.nansum(sr[m]) / np.nansum(rpm[m])})
        print(f"\n{lab}"); print(pd.DataFrame(rows).set_index("hm").round(2).to_string())
    q = aligned(case, run, lab)["discharge"]; q.index = pd.DatetimeIndex(q.index).normalize()
    q = q[(q.index.year >= 2006) & (q.index.year <= 2011)]
    qh = np.array([f"{i.month:02d}{'a' if i.day <= 15 else 'b'}" for i in q.index])
    flows["gauge"] = {h: q.obs[qh == h].mean() for h in HM}
    flows[lab] = {h: q.sim[qh == h].mean() for h in HM} | {"KGE": kge(q), "MayJun": kge(q[q.index.month.isin([5, 6])]),
                                                           "JulSep": kge(q[q.index.month.isin([7, 8, 9])])}
print("\nFlow by half-month (m3/s) and KGE, 2006-2011:")
print(pd.DataFrame(flows).T.round(2).to_string())
