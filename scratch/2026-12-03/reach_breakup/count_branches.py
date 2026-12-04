#!/usr/bin/env python3
"""How each stream reach's cover ends each spring: overflow onto the bed (grounded: the cover holds at least the flow's depth of
water) or in place, and whether a floating cover's stage rise above freeze-up passes Beltaos' (2003) threshold n*delta*h0 for
the three published coefficients (0 Restigouche, 0.80 SW Miramichi, 1.35 Peace) before it melts out.

    count_branches.py <case>:<rerun>:<sample suffix> ...
"""
import os, sys
import netCDF4 as nc, numpy as np, pandas as pd
WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
STREAM = 6  # domType of a stream domain
COEF = (0.0, 0.80, 1.35)
for arg in sys.argv[1:]:
    case, run, lab = arg.split(":")
    o = f"{WF}/runs/{case}/{run}/sample_{lab}/output"
    d = nc.Dataset(os.path.join(o, [f for f in os.listdir(o) if f.endswith("_day.nc") and "spinup" not in f][0]))
    t = pd.DatetimeIndex(pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False,
                                                    only_use_python_datetimes=True))).normalize()
    dt = np.ma.filled(d["domType"][:], -1)
    print(f"== {arg}")
    tot = {"springs": 0, "overflow": 0, "in place": 0, "ever floating": 0, **{f"beltaos {c}": 0 for c in COEF}}
    for h, k in zip(*np.where(dt == STREAM)):
        v = lambda n: pd.Series(np.ma.filled(d[n][:, h, k], np.nan), index=t)
        ice, dep = v("scalarLakeIceThick_mean"), v("scalarStreamDepth_mean")
        bed = v("scalarStreamBedIce_mean") if "scalarStreamBedIce_mean" in d.variables else ice * 0
        cover = ice > 0.01
        for y in sorted(set(t.year))[1:]:
            win = slice(f"{y-1}-10-01", f"{y}-07-31")
            c = cover[win]
            if not c.any():
                continue
            frz = c.idxmax()                                 # cover first forms
            spring = c[f"{y}-03-01":f"{y}-07-31"]
            if not spring.any():
                continue
            end = spring[::-1].idxmax()                      # last covered day
            tot["springs"] += 1
            jump = bed[end:end + pd.Timedelta(days=1)].max() - bed[end - pd.Timedelta(days=1):end].min()
            tot["overflow" if jump > 50 else "in place"] += 1
            sp = slice(f"{y}-03-01", end)
            floating = (ice[sp] * 917 / 1000 < dep[sp]) & cover[sp]
            if floating.any():
                tot["ever floating"] += 1
                hF, h0 = dep[frz], ice[win].max()
                for cf in COEF:
                    if ((dep[sp] - hF >= cf * h0) & floating).any():
                        tot[f"beltaos {cf}"] += 1
    print("  " + ", ".join(f"{k} {v}" for k, v in tot.items()))
