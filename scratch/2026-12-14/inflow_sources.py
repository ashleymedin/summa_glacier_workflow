#!/usr/bin/env python3
"""Stage-2 picks rerun with the inflow terms (sample_*_inflow): half-month means over the gauge's temperature years of the gauge and reach temperature,
the flow-weighted temperature of the lateral inflow (hillslope runoff) and of the surface inflow (lake/delta/wetland outflow) to the stream,
and the basin runoff split (surface, aquifer baseflow, glacier), mm/d, to see which inflow sets the reach temperature early and late in the season."""
import glob, sys
import netCDF4 as n, numpy as np, pandas as pd
R = "../../runs/"
CASES = [("Wolverine added", "wolverine_stream_delta", 121), ("Wolverine general", "wolverine_general_stream", 159), ("Gulkana added", "gulkana_stream", 160),
         ("Gulkana general", "gulkana_general_stream", 140), ("Lemon added", "lemon_stream_grus", 73), ("Slate added", "slate_added_stream", 1)]
def td(v): return pd.DatetimeIndex(pd.to_datetime(list(n.num2date(v[:], v.units, only_use_cftime_datetimes=False, only_use_python_datetimes=True)))).round("h").normalize()
F = lambda v: (lambda x: np.where(np.abs(x) > 1e10, np.nan, x))(np.ma.filled(v[:].astype(float), np.nan))
for lab, case, s in CASES:
    o = f"{R}{case}/stage2_r15_rerun/sample_{s}_inflow/output/"
    try: d = n.Dataset([x for x in glob.glob(o + "*_day.nc") if "spinup" not in x][0]); h = n.Dataset([x for x in glob.glob(o + "*_timestep.nc") if "spinup" not in x][0])
    except Exception as e: print(lab, "not ready", e); continue
    t = td(d["time"]); a = n.Dataset(R + case + "/summa_inputs/attributes.nc")
    ga = pd.Series(a["HRUarea"][:]).groupby(np.asarray(a["hru2gruId"][:])).sum(); w = ga.reindex(d["gruId"][:]).values; w = w / w.sum()
    df = pd.DataFrame(index=t)
    for k in ["SurfaceRunoff", "AquiferBaseflow"]: df[k] = F(d[f"basin__{k}_mean"]) @ w * 86400e3
    df["Glacier"] = F(d["glacierRoutedRunoff_mean"]) @ w * 86400e3
    df["RoutedT"] = np.nansum(F(d["averageRoutedRunoffTemp_mean"]) * w, 1) - 273.15
    ar = DOM = F(d["DOMarea_mean"])
    for k, wt in [("Lat", F(d["scalarStreamLatInflow_mean"])), ("Sfc", F(d["scalarStreamSfcInflow_mean"]) * ar)]:
        T = F(d[f"scalarStream{k}InflowTemp_mean"]); m = (T > 200) & np.isfinite(wt) & (wt > 0)
        df[f"{k}Q"] = np.where(m, wt, 0).sum((1, 2)) * (86400e3 / ga.sum() if k == "Sfc" else 1)
        df[f"{k}T"] = np.where(m, wt * T, 0).sum((1, 2)) / np.where(m, wt, 0).sum((1, 2)) - 273.15
    AT = F(d["scalarAquiferTemp_mean"]); df["AquiferT"] = np.nanmean(np.where(AT > 200, AT, np.nan), (1, 2)) - 273.15
    df["ReachT"] = pd.Series(F(h["T_reach"])[:, -1] - 273.15, index=td(h["time"])).groupby(level=0).mean()
    ev = h["evaluation"].groups["stream_temperature"]; ob = pd.Series(F(ev["obs"]), index=td(ev["time"])); ob = ob[~ob.index.duplicated()].dropna()
    if case.startswith("lemon"):
        g = n.Dataset("../../data/domain_LemonCreek/observations/calibration/USGS_15052000_daily_temperature.nc"); v = [k for k in g.variables if k not in ("time", "time_bnds")][0]
        ob = pd.Series(F(g[v]), index=td(g["time"])).dropna(); ob = ob.groupby(level=0).mean()
    if ob.mean() > 200: ob -= 273.15
    df["GaugeT"] = ob
    df = df[(df.index.year >= ob.index.min().year) & (df.index.year <= ob.index.max().year)]
    df["bin"] = df.index.month + (df.index.day > 15) * 0.5
    tab = df[df.index.month.isin([5, 6, 7, 8, 9, 10])].groupby("bin").mean()
    print(f"\n== {lab} ({case} {s}); LatQ m3/s summed over HRUs, SfcQ/runoff mm/d; temperatures C; bin 5 = 1-15 May, 5.5 = 16-31 May")
    print(tab[["GaugeT", "ReachT", "RoutedT", "LatT", "LatQ", "SfcT", "SfcQ", "AquiferT", "SurfaceRunoff", "AquiferBaseflow", "Glacier"]].round(2).to_string())
