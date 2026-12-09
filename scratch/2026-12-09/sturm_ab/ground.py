#!/usr/bin/env python3
"""Snow conductivity A/B: upland ground temperature (top soil Dec-Mar, 1 m annual) and peak snow depth, Jordan vs Sturm."""
import sys, numpy as np, netCDF4 as nc
RUNS = sys.argv[1]
CASES = [("wolverine_added_10b", 425), ("wolverine_general", 392), ("gulkana_added_10b", 403), ("gulkana_general", 417)]
def ground(path):
    d = nc.Dataset(path); d.set_auto_mask(False)
    T = d["mLayerTemp"][:]; H = d["mLayerHeight"][:]; dt = d["domType"][:]
    t = nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)
    mon = np.array([x.month for x in t]); dep = d["scalarSnowDepth_mean"][:]
    out = []
    for h in range(T.shape[2]):
        for m in range(T.shape[3]):
            if dt[h, m] != 1 or d["DOMarea_mean"][-1, h, m] <= 0: continue   # upland only
            top, deep = [], []
            for i in range(T.shape[0]):
                ifc = H[i, :, h, m]; s = np.where((ifc[:-1] >= -1e-9) & (ifc[:-1] < 1e5))[0]
                if not len(s): top.append(np.nan); deep.append(np.nan); continue
                top.append(T[i, s[0], h, m])
                mid = 0.5 * (ifc[s] + ifc[s + 1]); deep.append(T[i, s[np.argmin(abs(mid - 1.0))], h, m])
            top = np.array(top) - 273.16; deep = np.array(deep) - 273.16
            w = np.isin(mon, [12, 1, 2, 3])
            out.append((h + 1, np.nanmean(top[w]), np.nanmean(deep), np.nanmax(dep[:, h, m])))
    return out
print(f"{'case':22} hru  top_DJFM(J/S)   1m_annual(J/S)   maxdepth")
for c, n in CASES:
    r = {o: ground(f"{RUNS}/{c}/calibration_r13_rerun/sample_{n}_{o}/output/{c}_rank0001_sample000001_day.nc") for o in ("jrdn1991", "strm1997")}
    for a, b in zip(r["jrdn1991"], r["strm1997"]):
        print(f"{c:22} {a[0]:3d}  {a[1]:6.2f} {b[1]:6.2f}   {a[2]:6.2f} {b[2]:6.2f}   {a[3]:5.2f}")
