#!/usr/bin/env python3
"""Snowfall on the upland against the glacier by band, the searched values behind it, and each pick's summer snow budget: compare.py > compare.txt"""
import glob, netCDF4 as nc, numpy as np, pandas as pd
R = (("Wolverine added 464", "wolverine_added_10b/calibration_r16_rerun/sample_464_height2"), ("Wolverine general 392", "wolverine_general/calibration_r15_noflow_rerun/sample_392_height2"),
     ("Gulkana added 261", "gulkana_added_10b/calibration_r16_s43_rerun/sample_261_height2"), ("Gulkana added 434", "gulkana_added_10b/calibration_r16_s43_rerun/sample_434_height2"), ("Gulkana general 461", "gulkana_general/calibration_r16_rerun/sample_461_height2"),
     ("Gulkana added 261 factor", "gulkana_added_10b/calibration_r16_s43_rerun/sample_261_factor2"), ("Gulkana added 434 factor", "gulkana_added_10b/calibration_r16_s43_rerun/sample_434_factor2"), ("Gulkana general 461 factor", "gulkana_general/calibration_r16_rerun/sample_461_factor2"))
for name, r in R:
    s = f"runs/{r}_settings/"; v = {}
    for f in ("localParamInfo.txt", "basinParamInfo.txt"):
        for l in open(s + f):
            if "|" in l and not l.lstrip().startswith("!"): k = l.split("|"); v[k[0].strip()] = k[1].strip()
    for f in sorted(glob.glob(f"runs/{r}/output/*sample1_trialParams.nc")):
        with nc.Dataset(f) as d:
            for k in d.variables:
                x = np.ma.filled(d[k][:].astype(float), np.nan).ravel() if d[k].dtype.kind == "f" else np.array([]); x = np.unique(x[np.isfinite(x) & (x > -900)].round(4)); v[k] = x[:4].tolist() if len(x) else v.get(k)
    print("\n" + name + "\n  " + "; ".join(f"{k} {v[k]}" for k in ("frozenPrecipMultip", "liquidPrecipMultip", "albedoMax", "albedoMinWinter", "albedoMinSpring", "albedoDecayRate", "albedoRefresh", "tempCritRain", "z0Snow", "heightCanopyTop", "precipElevGrad") if k in v))
    y = nc.Dataset([x for x in glob.glob(f"runs/{r}/output/*_day.nc") if "spinup" not in x][0]); t = pd.to_datetime(nc.num2date(y["time"][:], y["time"].units, only_use_cftime_datetimes=False)); m = (t >= "2005-10") & (t < "2015-10")
    c = nc.Dataset(s + "coldState.nc"); sl = np.ma.filled(c["DOMtan_slope"][0].astype(float), np.nan); typ = nc.Dataset(s + "coldState_cold.nc")["domType"][0]
    g = lambda k: np.ma.filled(y[k + "_mean"][m].astype(float), np.nan) * 86400; F, L, M = g("scalarSnowfall"), g("scalarRainfall"), t[m].month; A = np.ma.filled(y["DOMarea_mean"][m].astype(float), 0)
    for h in range(F.shape[1]):
        o = []
        for d in range(F.shape[2]):
            if A[:, h, d].mean() > 1e4: o.append(f"{ {1: 'upland', 2: 'ice', 3: 'low ice', 4: 'debris'}.get(int(typ[h, d]), '?')} {A[:, h, d].mean() / 1e6:.1f} km2 slope {np.degrees(np.arctan(sl[h, d])):.0f}: snow {np.nansum(F[:, h, d]) / 10:.0f} rain {np.nansum(L[:, h, d]) / 10:.0f}")
        print(f"  band {h + 1}: " + " | ".join(o))
