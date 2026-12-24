#!/usr/bin/env python3
"""Snow test: basin SWE by winter against SWEML, and each permafrost HRU's soil at the bottom (3.4 m mid-point) and thaw depth by year: read_snow.py"""
import os, netCDF4 as n, numpy as np, pandas as pd
os.chdir(os.path.dirname(os.path.abspath(__file__))); D = "../../../data/domain_MatanuskaValley"; I = "../../../runs/matanuska_general_valley/summa_inputs"
PF = [4, 8, 12, 16, 19, 20, 23, 24, 27, 28]; F = lambda v: np.ma.filled(v[...].astype(float), np.nan)
s = n.Dataset(f"{D}/observations/calibration/matanuska_sweml_swe.nc"); ob = pd.Series(F(s["swe_obs"]), pd.to_datetime(n.num2date(s["time"][:], s["time"].units, only_use_cftime_datetimes=False)))
c = n.Dataset(f"{I}/coldState.nc"); c.set_auto_mask(False); area = c["DOMarea"][...].reshape(28, 4); area = np.where((area > 0) & (area < 1e12), area, 0); el = n.Dataset(f"{I}/attributes.nc")["elevation"][:]
at = pd.read_csv(f"{D}/attributes/permafrost/hru_permafrost.csv", keep_default_na=False, na_values=[""]).set_index("hru")
print("SWEML units", getattr(s["swe_obs"], "units", "?"), "| span", ob.index[0].date(), ob.index[-1].date(), "| upland share of area %.2f" % (area[:, 0].sum() / area.sum()))
for l in ("x1", "x0.5", "x0.25"):
    d = n.Dataset(f"w_{l}/output/matanuska_general_valley_day.nc"); t = pd.to_datetime(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)); v = d["scalarSWE"]; x = F(v); dm = v.dimensions
    if dm.index("hru") > dm.index("dom"): x = np.swapaxes(x, 1, 2)
    x = np.where((x < 0) | (x > 1e6), 0, x); up = pd.Series((x[:, :, 0] * area[:, 0]).sum(1) / area[:, 0].sum(), t); al = pd.Series(np.nansum(x * area, (1, 2)) / area.sum(), t)
    j = pd.concat([up, al, ob], axis=1, keys=["up", "all", "obs"], sort=True).dropna(); a = j[j.index.month == 4]
    print(f"\n== {l}: April mean SWE mm by year (upland, whole basin, SWEML)", {int(y): g.mean().round().astype(int).tolist() for y, g in a.groupby(a.index.year)}, "| peak upland by year", up.groupby(up.index.year).max().round().astype(int).tolist())
    h = n.Dataset(f"w_{l}/output/matanuska_general_valley_timestep.nc"); T = h["mLayerTemp"]; th = pd.to_datetime(n.num2date(h["time"][:], h["time"].units, only_use_cftime_datetimes=False)); sel = np.arange(0, len(th), 24); m = th[sel]; wy = m.year + (m.month > 9); dep = None
    ns0 = int(c["nSnow"][0, 0]); dz = c["mLayerDepth"][ns0:ns0 + 8, 0, 0]; z = np.cumsum(dz) - dz / 2
    if l == "x1": print("mLayerTemp dims", T.dimensions, "layer mid-points", z.round(2))
    for hru in PF:
        idx = [sel if q == "time" else hru - 1 if q == "hru" else 0 if q == "dom" else slice(None) for q in T.dimensions]; y = np.ma.filled(T[tuple([slice(None, None, 24) if q == "time" else i for q, i in zip(T.dimensions, idx)])].astype(float), np.nan)
        y = np.where((y > 150) & (y < 350), y, np.nan); k = np.isfinite(y).sum(1); so = y[np.arange(len(y))[:, None], np.maximum(k, 8)[:, None] - 8 + np.arange(8)] - 273.16; q = pd.DataFrame(so, m)
        g = q.groupby(wy); mean = g.mean(); mx = g.max(); thaw = [(z[np.where(r > 0)[0].max()] if (r > 0).any() else 0) for r in mx.values]
        print(f"  HRU {hru:2d} {el[hru-1]:5.0f} m map T2m {at.loc[hru,'T2m']:5.2f} ALT {at.loc[hru,'ALT']:.1f} | mean T at {z[-1]:.1f} m", mean[7].round(1).tolist(), "| deepest thawed layer m", np.round(thaw, 1).tolist())
