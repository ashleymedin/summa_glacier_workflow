#!/usr/bin/env python3
"""Slate 113 with and without overflow: scores, May-July water, and per reach the overflow date, the bed ice then, the
date the bed ice is gone, and the date the water first passes 0.3 C, against the gauge's.

    compare_ovf.py <base label> <overflow label>
"""
import os, sys
import netCDF4 as nc, numpy as np, pandas as pd
WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, WF)
from plot_slate_runs import aligned, kge, rmse
CASE, RUN = "slate_stream_org_ir", "mc_org_ir_rerun"
def day(lab):
    d = nc.Dataset(f"{WF}/runs/{CASE}/{RUN}/sample_{lab}/output/{CASE}_rank0001_sample000001_day.nc")
    t = pd.DatetimeIndex(pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False,
                                                    only_use_python_datetimes=True))).normalize()
    return d, t
for lab in sys.argv[1:]:
    ev = aligned(CASE, RUN, lab); q = ev["discharge"]["2006":"2011"]; T = ev["stream_temperature"]["2006":"2011"]
    Tm = T.groupby(T.index.month).mean(); sp = T[T.index.month.isin([5, 6])]
    print(f"== {lab}: Q KGE {kge(q):.3f}  T RMSE {rmse(T):.3f}  May-Jun T RMSE {rmse(sp):.3f}  T obs/sim May {Tm.obs[5]:.2f}/{Tm.sim[5]:.2f}"
          f" Jun {Tm.obs[6]:.2f}/{Tm.sim[6]:.2f} Jul {Tm.obs[7]:.2f}/{Tm.sim[7]:.2f}")
    d, t = day(lab); ids = list(d["hruId"][:]); g = ev["stream_temperature"].reindex(t)
    for y in range(2006, 2012):
        s = slice(f"{y}-04-15", f"{y}-07-01"); go = g.obs[s]
        row = [f"{y} gauge>0.3 {go[go > 0.3].index.min():%m-%d}"]
        for hid in (10, 11, 12):
            h = ids.index(hid)
            v = lambda n: pd.Series(np.ma.filled(d[n][:, h, 1], np.nan), index=t)[s]
            ice, Tw = v("scalarLakeIceThick_mean"), v("scalarStreamTemp_mean") - 273.15
            w = Tw[Tw > 0.3].index.min()
            txt = f"{hid}: cover gone {ice[ice < 0.01].index.min():%m-%d} T>0.3 {w:%m-%d}"
            if "scalarStreamBedIce_mean" in d.variables:
                b = v("scalarStreamBedIce_mean")
                on = b[b > 1].index.min()
                txt += f" bed ice {'-' if pd.isna(on) else f'{on:%m-%d} {b[on]/917:.2f} m, gone {b[on:][b[on:] < 1].index.min():%m-%d}'}"
            row.append(txt)
        print("  " + " | ".join(row))
