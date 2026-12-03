#!/usr/bin/env python3
"""Slate's spring water-temperature rise by half-month, mean over 2006-2011: the gauge, the lower reach's water, the water
reaching the three reaches (inflow-weighted), their inflow against the gauge's flow, and the air over the stream HRUs.

    rise.py <case>:<rerun>:<sample suffix> ...
"""
import os, sys
import netCDF4 as nc, numpy as np, pandas as pd
WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, WF)
from plot_slate_runs import aligned
STREAM_IDS = [10, 11, 12]  # hruId of the stream HRUs; the output orders HRUs by GRU
for arg in sys.argv[1:]:
    case, run, lab = arg.split(":")
    d = nc.Dataset(f"{WF}/runs/{case}/{run}/sample_{lab}/output/{case}_rank0001_sample000001_day.nc")
    t = pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))
    t = pd.DatetimeIndex(t).normalize()
    STREAM_HRUS = [list(d['hruId'][:]).index(h) for h in STREAM_IDS]
    g = lambda v: np.asarray(d[v][:]).reshape(len(t), d[v].shape[1], -1)[:, :, 0]  # (time, hru), stream HRU's first domain
    # stream variables sit on the stream domain; take the largest-magnitude domain per HRU
    def dom(v):
        a = np.asarray(d[v][:]); a = a.reshape(len(t), a.shape[1], -1)
        a = np.where(np.abs(a) > 1e20, np.nan, a)
        return np.nanmax(a, axis=2)
    inflow, tin, tst, air = dom("scalarStreamLatInflow_mean"), dom("scalarStreamLatInflowTemp_mean"), dom("scalarStreamTemp_mean"), g("airtemp_mean")
    q = aligned(case, run, lab)
    df = pd.DataFrame({"gauge_T": q["stream_temperature"].obs, "model_T": q["stream_temperature"].sim,
                       "Qobs": q["discharge"].obs, "Qsim": q["discharge"].sim}).reindex(t)
    w = np.nan_to_num(inflow[:, STREAM_HRUS]).clip(0)
    df["inflow_T"] = np.nansum(w * (tin[:, STREAM_HRUS] - 273.15), axis=1) / np.where(w.sum(1) > 0, w.sum(1), np.nan)
    df["reach3_T"] = tst[:, STREAM_HRUS[-1]] - 273.15
    df["air_T"] = air[:, STREAM_HRUS].mean(1) - 273.15
    df = df["2006":"2011"]
    df["half"] = df.index.month.astype(str).str.zfill(2) + np.where(df.index.day <= 15, "a", "b")
    out = df[df.index.month.isin([5, 6, 7, 8])].groupby("half")[["gauge_T", "model_T", "reach3_T", "inflow_T", "air_T", "Qobs", "Qsim"]].mean()
    print(f"== {arg}"); print(out.round(2).to_string())
