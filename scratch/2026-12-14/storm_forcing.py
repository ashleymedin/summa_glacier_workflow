#!/usr/bin/env python3
"""Largest Aug-Nov gauge peaks (WY2006-15) against the basin-mean forcing rain of the three days to the peak and the picks' simulated peak, all in mm/d over the basin."""
import glob
import netCDF4 as n, numpy as np, pandas as pd
R = "../../runs/"
CASES = [("Lemon added", "lemon_grus_snow", "../../data/domain_LemonCreek_grus/forcing/SUMMA_input/station_corrected", "calibration_r15_rerun/sample_396_aligned_cal", "LemonCreek", "15052000"),
         ("Lemon general", "lemon_general_grus", "../../data/domain_LemonCreek_general_grus/forcing/SUMMA_input", "calibration_r15_rerun/sample_358_aligned_cal", "LemonCreek", "15052000"),
         ("Slate added", "slate_added_stream", R + "slate_added_stream/forcing", "stage2_r15_rerun/sample_1_r15", "SlateCreek", "15564879"),
         ("Wolverine general", "wolverine_general", None, "calibration_r15_nse_rerun/sample_467_aligned", "Wolverine", "15236900")]
def dates(v): return pd.DatetimeIndex(pd.to_datetime(list(n.num2date(v[:], v.units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))))
for lab, case, fdir, run, dom, gid in CASES:
    a = n.Dataset(R + case + "/summa_inputs/attributes.nc"); area = pd.Series(a["HRUarea"][:], index=a["hruId"][:]); A = area.sum()
    if fdir is None: fdir = open(R + case + "/forcing_path.txt").read().strip()
    P, T = [], []
    for f in sorted(glob.glob(fdir + "/*.nc")):
        d = n.Dataset(f); t = dates(d["time"])
        if t[-1] < pd.Timestamp("2005-08-01") or t[0] > pd.Timestamp("2015-12-01"): continue
        w = area.reindex(d["hruId"][:]).values / A
        P.append(pd.Series(d["pptrate"][:] @ w * 3600, index=t)); T.append(pd.Series(d["airtemp"][:] @ w - 273.15, index=t))
    P = pd.concat(P).resample("D").sum(); T = pd.concat(T).resample("D").mean()
    g = n.Dataset(f"../../data/domain_{dom}/observations/calibration/USGS_{gid}_daily_flow.nc"); v = [k for k in g.variables if k not in ("time", "time_bnds")][0]
    Q = pd.Series(np.ma.filled(g[v][:].astype(float), np.nan), index=dates(g["time"]).normalize()) * 86400e3 / A
    h = n.Dataset([x for x in glob.glob(R + case + "/" + run + "/output/*_timestep.nc") if "spinup" not in x][0])["evaluation"].groups["discharge"]
    S = pd.Series(np.ma.filled(h["sim"][:].astype(float), np.nan), index=dates(h["time"]).normalize()) * 86400e3 / A
    S = S.groupby(level=0).mean()
    q = Q[(Q.index >= "2005-10-01") & (Q.index < "2015-10-01") & Q.index.month.isin([8, 9, 10, 11])].dropna()
    pk = q[(q == q.rolling(11, center=True, min_periods=1).max())].sort_values(ascending=False).head(10)
    print(f"\n{lab}  (area {A/1e6:.1f} km2; mm/d; rain = raw forcing, before multipliers)")
    print("  peak date    gauge  sim(max +-1d)  rain 3d  rain 7d  T 3d")
    rat = []
    for t, x in pk.items():
        p3 = P[t - pd.Timedelta("2D"):t].sum(); p7 = P[t - pd.Timedelta("6D"):t].sum(); s = S[t - pd.Timedelta("1D"):t + pd.Timedelta("1D")].max()
        print(f"  {t:%Y-%m-%d}  {x:6.1f}  {s:6.1f}        {p3:6.1f}   {p7:6.1f}  {T[t - pd.Timedelta('2D'):t].mean():5.1f}"); rat.append((x, p3))
    print(f"  mean gauge peak / 3-day rain: {np.mean([r[0] for r in rat]) / np.mean([r[1] for r in rat]):.2f}")
