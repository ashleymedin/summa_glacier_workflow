#!/usr/bin/env python3
"""Slate HRU 7 against Coldfoot SNOTEL 958 (soil at 5, 20 and 51 cm as true daily means and at 00:00 AKST, which is what NRCS daily soil values are read at), with the ground's heat budget by month.
slate_check.py RUN_FOLDER [...]   (run.sh's slate reruns)"""
import glob, json, sys
import numpy as np, pandas as pd, xarray as xr
j = json.load(open("data/domain_SlateCreek/observations/snotel/coldfoot_958_daily.json")); j = j if isinstance(j, list) else [j]
o = {}
for e in j[0]["data"]:
    k = e["stationElement"]; v = pd.Series({pd.Timestamp(x["date"]): x.get("value") for x in e["values"]}, dtype=float)
    if k["elementCode"] == "STO": v = (v - 32) / 1.8; o[{-2: 5, -8: 20, -20: 51}[k["heightDepth"]]] = v.where(v.abs() < 45)
    elif k["elementCode"] == "WTEQ": o["swe"] = v * 25.4
o = pd.DataFrame(o)["2005-10":"2015-09"]; o = o[o[[5, 20, 51]].notna().all(axis=1)]
summary = {}
for run in sys.argv[1:]:
    g = lambda s: [x for x in glob.glob(f"{run}/output/*{s}.nc") if "spinup" not in x][0]
    H = xr.open_dataset(g("_timestep")); D = xr.open_dataset(g("_day")); i = list(D.hruId.values).index(7)
    t = pd.to_datetime(H.time.values).round("h") - pd.Timedelta(hours=9)
    mid = np.array([.0125, .0625, .175, .375, .75, 1.25, 2., 3.25])
    dz = np.ma.masked_less(xr.open_dataset(run.rstrip("/") + "_settings/coldState.nc").mLayerDepth.values[:, i, 0], 0).compressed()[:8]; mid = np.cumsum(dz) - dz / 2
    def soil(v, m):  # the last m layers or interfaces, below any snow
        x = H[v].isel(hru=i, dom=0).values; x = np.where(np.abs(x) < 1e8, x, np.nan); x = np.where(x < -9000, np.nan, x)
        n = np.isfinite(x).sum(1); return x[np.arange(len(x))[:, None], np.maximum(n, m)[:, None] - m + np.arange(m)]
    T = soil("mLayerTemp", 8) - 273.16
    M = pd.DataFrame({z: [np.interp(z / 100, mid, r) for r in T] for z in (5, 20, 51)}, t); M[325] = T[:, 7]
    day = M.resample("D").mean(); z0 = M[(t.hour == 0) & ~t.duplicated()]; x = pd.concat([day, z0, o], axis=1, keys=["mean", "00h", "obs"], join="inner").dropna()
    print("\n==", run, "days", len(x)); print(x.groupby(x.index.month).mean().round(1).to_string())
    C, A, L = soil("iLayerConductiveFlux", 9), soil("iLayerAdvectiveFlux", 9), soil("mLayerVolFracLiq", 8)
    td = pd.to_datetime(D.time.values) - pd.Timedelta(hours=21)
    f = {k[6:]: D[k + "_mean"].isel(hru=i, dom=0).values for k in ("scalarGroundAbsorbedSolar", "scalarBelowCanopySolar", "scalarLWNetGround", "scalarSenHeatGround", "scalarLatHeatGround", "scalarGroundAdvectiveHeatFlux", "scalarLAI")}
    f["CanairC"] = D.scalarCanairTemp_mean.isel(hru=i, dom=0).values - 273.16
    B = pd.DataFrame(f, td); q = B.groupby(B.index.month).mean()
    F = pd.DataFrame({"cond top": C[:, 0], "adv top": A[:, 0], "cond 25cm": C[:, 3], "adv 25cm": A[:, 3], "cond 1m": C[:, 5], "adv 1m": A[:, 5], "liq 1cm": L[:, 0], "liq 6cm": L[:, 1], "liq 18cm": L[:, 2], "liq 38cm": L[:, 3]}, t)
    print(pd.concat([q, F.groupby(t.month).mean()], axis=1).round(2).to_string()); print("yearly sums, MJ/m2:", (F.iloc[:, :6].mean() * 31.56).round(1).to_dict())
    s = x.index.month.isin([6, 7, 8]); w = x.index.month.isin([12, 1, 2, 3])
    summary[run.split("_g_")[-1]] = {f"{n} {z}cm": (x["00h"][z] - x.obs[z])[m].mean() for n, m in (("JJA", s), ("DJFM", w)) for z in (5, 20, 51)} | {"year 51cm": (x["00h"][51] - x.obs[51]).mean(), "3.25 m mean": day[325].mean()}
    b = D.mLayerTemp if "mLayerTemp" in D else None
print("\nbias against 958 at the same hour, C\n", pd.DataFrame(summary).round(2).to_string())
