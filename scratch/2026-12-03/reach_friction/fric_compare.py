#!/usr/bin/env python3
"""Stream temperature before and after the reach-friction change: monthly mean model and gauge temperature (May-Sep),
bias, RMSE and KGE over all days, and the mean friction heat of each stream domain in June-July where it was written.

    fric_compare.py <case>:<rerun>:<old suffix>:<new suffix> ...
"""
import os, sys, glob
import netCDF4 as nc, numpy as np, pandas as pd
WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, WF)
from plot_slate_runs import aligned, kge, rmse


def friction(case, run, lab):
    f = [p for p in glob.glob(f"{WF}/runs/{case}/{run}/sample_{lab}/output/*_day.nc") if "spinup" not in p][0]
    d = nc.Dataset(f)
    if "scalarStreamFrictionHeat_mean" not in d.variables:
        return None
    t = pd.DatetimeIndex(pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False,
                                                    only_use_python_datetimes=True))).normalize()
    a = np.asarray(d["scalarStreamFrictionHeat_mean"][:]).reshape(len(t), d["hruId"].shape[0], -1)
    a = np.nanmax(np.where(np.abs(a) > 1e20, np.nan, a), axis=2)
    keep = np.nanmax(a, axis=0) > 0
    jj = t.month.isin([6, 7])
    return pd.Series(np.nanmean(a[jj][:, keep], axis=0), index=np.asarray(d["hruId"][:])[keep]).round(1)


for arg in sys.argv[1:]:
    case, run, old, new = arg.split(":")
    o, n = aligned(case, run, old)["stream_temperature"], aligned(case, run, new)["stream_temperature"]
    df = pd.DataFrame({"gauge": o.obs, "old": o.sim, "new": n.sim}).dropna()
    m = df[df.index.month.isin(range(5, 10))].groupby(df.index[df.index.month.isin(range(5, 10))].month).mean()
    m["new-old"] = m.new - m.old
    print(f"== {case} {run} {old} -> {new}")
    print(m.round(2).to_string())
    for s in ("old", "new"):
        x = df.rename(columns={s: "sim", "gauge": "obs"})[["sim", "obs"]]
        print(f"  {s:3s} bias {np.mean(x.sim - x.obs):+.2f}  rmse {rmse(x):.2f}  kge {kge(x):.3f}")
    for s in (old, new):
        fr = friction(case, run, s)
        if fr is not None:
            print(f"  friction Jun-Jul W m-2 ({s}): " + ", ".join(f"hru {h}: {v}" for h, v in fr.items()))
