#!/usr/bin/env python3
"""The tributary case with and without the upland's snow over the tributary: monthly bias, RMSE and trend at the gauge, the tributary's cover, its heat and the snow it melts, and the water and heat that must balance: check.py <run folder> <W> ..."""
import glob, sys
import netCDF4 as n, numpy as np, pandas as pd
R = "runs/" + sys.argv[1] + "/sample_"; day = lambda t: (t - pd.Timedelta("9h30min")).normalize()
tm = lambda d: pd.to_datetime(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)); f1 = lambda p, k: [x for x in glob.glob(f"{p}/output/*_{k}.nc") if "spinup" not in x][0]
o = n.Dataset("data/domain_Wolverine/observations/calibration/USGS_15236900_daily_temperature.nc"); v = [x for x in o.variables if x.endswith("_obs")][0]; O = pd.Series(np.ma.filled(o[v][:].astype(float), np.nan), index=day(tm(o))); O = O - 273.15 if O.max() > 200 else O
for w in sys.argv[2:]:
    p = R + w; d = n.Dataset(f1(p, "timestep")); t = tm(d); T = pd.DataFrame(np.ma.filled(d["T_reach"][:].astype(float), np.nan) - 273.15, index=day(t)).groupby(level=0).mean(); Q = pd.DataFrame(np.ma.filled(d["Q_reach"][:, :, 0].astype(float), np.nan), index=t); g = int(Q.mean().argmax()); k = 1 - g
    e = (T[g] - O).dropna(); print(f"\n== {w}: RMSE to Sep 2022 {np.sqrt((e[:'2022-09']**2).mean()):.2f}, after {np.sqrt((e['2022-10':]**2).mean()):.2f}; bias", e.groupby(e.index.month).mean().round(2).loc[4:11].to_dict()); print("tributary T by month", T[k].groupby(T.index.month).mean().round(2).tolist())
    y = n.Dataset(f1(p, "day")); td = tm(y); h = np.ma.filled(y["hruId"][:], 0).tolist(); dt = np.ma.filled(y["domType"][:], 0) if "domType" in y.variables else None; A = np.ma.filled(y["DOMarea_mean"][:].astype(float), 0); A[A < 0] = 0
    if "scalarStreamSnowCover_mean" in y.variables:
        c = np.ma.filled(y["scalarStreamSnowCover_mean"][:].astype(float), np.nan); ij = [(i, j) for i in range(c.shape[1]) for j in range(c.shape[2]) if 0 <= np.nanmax(np.where(np.abs(c[:, i, j]) < 2, c[:, i, j], np.nan)) if np.isfinite(c[:, i, j]).any() and np.nanmax(np.where(np.abs(c[:, i, j]) < 2, c[:, i, j], -1)) > 0]
        for i, j in ij:
            x = lambda q: pd.Series(np.ma.filled(y[q + "_mean"][:, i, j].astype(float), np.nan), index=td); C, H, B = x("scalarStreamSnowCover"), x("scalarStreamSnowHeat"), x("scalarStreamBankMelt"); wf = x("scalarStreamWetFrac"); a = A[0, i, j]; m = td.month
            print(f"HRU {h[i]} dom {j} {a:.0f} m2: cover by month", C.groupby(m).mean().round(2).tolist()); ty = (H * wf).groupby(td.year).sum() * 86400 * a / 1e12; my = B.groupby(td.year).sum() * 86400 * a * 1000 / 1e6; print("heat to snow TJ/yr", ty.round(1).iloc[1:-1].tolist()); print("snow melted 1e6 kg/yr", my.round(1).iloc[1:-1].tolist(), "MJ/kg", round(ty.iloc[1:-1].sum() / my.iloc[1:-1].sum(), 3))
    s = np.ma.filled(y["scalarSWE_mean"][:].astype(float), 0); s[np.abs(s) > 1e6] = 0; U = pd.DataFrame(s[:, :, 0], index=td, columns=h); print("upland SWE 1 Jun, mm", U[(td.month == 6) & (td.day == 1)].mean().round(0).to_dict()); print("mean flow", Q[g].mean().round(4), "tributary", Q[k].mean().round(4))
    if "basin__StorageChange" in d.variables: S = np.ma.filled(d["basin__StorageChange"][:].astype(float), np.nan); print("storage change, kg m-2 a year", (np.nanmean(S, 0) * 3.156e7).round(2))
