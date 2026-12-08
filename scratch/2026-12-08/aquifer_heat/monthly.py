#!/usr/bin/env python3
"""Trial 133 rerun with aquifer outputs: monthly means (WY2016-26) per HRU/domain of aquifer storage, temperature, baseflow and
recharge, the top bedrock layer's temperature and depth, the reach's lateral inflow and its temperature, and gauge water T, model
against observed.

    monthly.py RUN_DIR
"""
import sys, os
import numpy as np, pandas as pd, netCDF4 as nc

run = sys.argv[1]
obs = "/Users/amedin/Research/SummaSundials/summa_glacier_workflow/data/domain_Wolverine/observations/calibration/USGS_15236900_daily_temperature.nc"
d = nc.Dataset(os.path.join(run, "output", "wolverine_stream_delta_rank0001_sample000001_day.nc"))
t = pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))
keep = (t >= "2015-10-01")
mon = t[keep].month
dt = np.ma.filled(d["domType"][:], -1)
nb = 2  # bedrock layers at the base of the soil (set below from the depths if they differ)


def mm(x):
    return pd.Series(np.asarray(x)[keep]).groupby(mon.values).mean()


rows = {}
for h in range(dt.shape[0]):
    for k in range(dt.shape[1]):
        if dt[h, k] < 0:
            continue
        S = d["scalarAquiferStorage_mean"][:, h, k] if d["scalarAquiferStorage_mean"].ndim == 3 else None
        def g(v):
            a = d[v]
            return np.ma.filled(a[:, h, k] if a.ndim == 3 else a[:, h], np.nan)
        lab = f"hru{h + 1}/dom{k + 1}(type{dt[h, k]})"
        rows[lab] = pd.DataFrame({"S_m": mm(g("scalarAquiferStorage_mean")), "Taq_C": mm(g("scalarAquiferTemp_mean") - 273.16),
                                  "Qb_mm_d": mm(g("scalarAquiferBaseflow_mean") * 8.64e7), "R_mm_d": mm(g("scalarAquiferRecharge_mean") * 8.64e7)})
        T = d["mLayerTemp"]; z = d["mLayerDepth"]
        TT = np.ma.filled(T[:, :, h, k] if T.ndim == 4 else T[:, :, h], np.nan)
        ZZ = np.ma.filled(z[:, :, h, k] if z.ndim == 4 else z[:, :, h], np.nan)
        rows[lab]["layers_bottom_C"] = None
        last = [np.nanmax(np.where(np.isfinite(ZZ[i]) & (ZZ[i] > 0) & (TT[i] > 0))[0]) if np.any(np.isfinite(TT[i]) & (TT[i] > 0)) else -1 for i in range(len(t))]
        bot = np.array([TT[i, j] - 273.16 if j >= 0 else np.nan for i, j in enumerate(last)])
        rows[lab]["T_bottom_C"] = mm(bot)
        rows[lab]["dz_bottom_m"] = mm(np.array([ZZ[i, j] if j >= 0 else np.nan for i, j in enumerate(last)]))
        rows[lab] = rows[lab].drop(columns="layers_bottom_C")
for lab, df in rows.items():
    if df["S_m"].abs().sum() > 0 or "type6" in lab:
        print(lab); print(df.round(3).to_string()); print()

s = d["scalarStreamLatInflow_mean"]; st = d["scalarStreamLatInflowTemp_mean"]; sw = d["scalarStreamTemp_mean"]
for h in range(dt.shape[0]):
    for k in range(dt.shape[1]):
        if dt[h, k] == 6:
            g = lambda a: np.ma.filled(a[:, h, k] if a.ndim == 3 else a[:, h], np.nan)
            print("stream", pd.DataFrame({"latQ_m3s": mm(g(s)), "latT_C": mm(g(st) - 273.16), "streamT_C": mm(g(sw) - 273.16)}).round(3).to_string())
o = nc.Dataset(obs); to = pd.to_datetime(nc.num2date(o["time"][:], o["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))
ob = pd.Series(np.ma.filled(o["t_obs"][:].squeeze().astype(float), np.nan), index=to.normalize())
ts = nc.Dataset(os.path.join(run, "output", "wolverine_stream_delta_rank0001_sample000001_timestep.nc"))
tt = pd.to_datetime(nc.num2date(ts["time"][:], ts["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))
tr = pd.Series(np.ma.filled(ts["T_reach"][:, 0], np.nan), index=tt).resample("D").mean()
tr = tr - 273.15 if tr.mean() > 100 else tr
j = pd.concat([tr.rename("model"), ob.rename("obs")], axis=1).dropna()
j = j[j.index >= "2015-10-01"]
print("gauge water T (days with obs)"); print(j.groupby(j.index.month).agg(["mean", "count"]).round(2).to_string())
