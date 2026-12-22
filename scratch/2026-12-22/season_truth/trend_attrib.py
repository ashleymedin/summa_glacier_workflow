#!/usr/bin/env python3
"""Does flow, sun, air or groundwater share (specific conductance) carry the warming at Wolverine's gauge? Trend per decade of daily max, min, mean temperature by month with each set of terms held, errors by whole-year bootstrap: trend_attrib.py <dir with dv_0000{1,2,3}.rdb>."""
import glob, io, os, sys, urllib.request
import netCDF4 as n, numpy as np, pandas as pd
S = sys.argv[1]
def dt(d): return pd.DatetimeIndex(pd.to_datetime(list(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))).round("h"))
def dv(p, s, f):
    f = f"{S}/{f}"
    if not os.path.exists(f): open(f, "w").write(urllib.request.urlopen(f"https://waterservices.usgs.gov/nwis/dv/?format=rdb&sites=15236900&parameterCd={p}&statCd={s}&startDT=2016-01-01&endDT=2026-12-01").read().decode())
    x = pd.read_csv(f, sep="\t", comment="#", dtype=str).iloc[1:]; return pd.to_numeric(x.set_index(pd.to_datetime(x.datetime))[[k for k in x if k.endswith("_" + s)][0]], errors="coerce")
X = pd.DataFrame({"max": dv("00010", "00001", "dv_00001.rdb"), "min": dv("00010", "00002", "dv_00002.rdb"), "mean": dv("00010", "00003", "dv_00003.rdb"), "Q": dv("00060", "00003", "dv_q.rdb") * .0283168, "SC": dv("00095", "00003", "dv_sc.rdb")})
X["range"] = X["max"] - X["min"]; X["lnQ"] = np.log(X.Q); X["lnSC"] = np.log(X.SC)
F = []
for f in sorted(glob.glob("runs/wolverine_stream_delta/forcing/*.nc")):
    if not any(str(y) in os.path.basename(f) for y in range(2016, 2027)): continue
    q = n.Dataset(f); i = (dt(q) - pd.Timedelta("9h")).normalize(); F.append(pd.DataFrame({k: q[v][:].reshape(len(i), -1)[:, 0] for k, v in (("SW", "SWRadAtm"), ("Ta", "airtemp"))}, index=i))
X = X.join(pd.concat(F).groupby(level=0).mean()); X["yr"] = (X.index.year - 2021) / 10
R = np.random.default_rng(0)
def fit(D, y, t): A = np.c_[np.ones(len(D)), D[["yr"] + t].values]; return np.linalg.lstsq(A, D[y].values, rcond=None)[0][1]
for m in (6, 7, 8, 9):
    D = X[(X.index.month == m)].dropna(subset=["max", "min", "mean", "Q", "SW"]); C = D.dropna(subset=["SC"]); ys = D.index.year.unique(); print(f"\nmonth {m}: {len(D)} days, {len(ys)} years; with SC {len(C)} days to {C.index.year.max()}; trend/decade (SC {fit(C, 'SC', []):.1f} uS/cm, at fixed flow {fit(C, 'SC', ['lnQ']):.1f}; lnQ {fit(D, 'lnQ', []):.2f}; SW {fit(D, 'SW', []):.0f} W/m2)")
    for lab, E, t in (("year only", D, []), ("sun, air, flow", D, ["SW", "Ta", "lnQ"]), ("year only, SC days", C, []), ("sun, air, flow, SC days", C, ["SW", "Ta", "lnQ"]), ("sun, air, flow, SC", C, ["SW", "Ta", "lnQ", "SC"])):
        o = []
        for y in ("mean", "max", "min", "range"):
            g = {k: v for k, v in E.groupby(E.index.year)}; k = list(g); b = [fit(pd.concat([g[j] for j in R.choice(k, len(k))]), y, t) for _ in range(300)]; o.append(f"{y} {fit(E, y, t):5.2f} +- {np.nanstd(b):.2f}")
        print(f"  {lab:26s}", "  ".join(o))
    A = np.c_[np.ones(len(C)), C[["yr", "SW", "Ta", "lnQ", "SC"]]]; print("  coefficients (yr, 100 W/m2, 10 K, lnQ, 10 uS/cm):", {y: (np.linalg.lstsq(A, C[y], rcond=None)[0][1:] * [1, 100, 10, 1, 10]).round(2).tolist() for y in ("mean", "range")})
