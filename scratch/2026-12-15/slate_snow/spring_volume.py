#!/usr/bin/env python3
"""Slate: gauge runoff over Apr-Jun (mm over the basin) against each product's peak SWE, by water year."""
import numpy as np, pandas as pd, xarray as xr
OBS = "data/domain_SlateCreek/observations/calibration/"
def series(f, v):
    d = xr.open_dataset(OBS + f)
    return pd.Series(d[v].values, index=(pd.to_datetime(d.time.values) - pd.Timedelta("1D")).normalize())
at = xr.open_dataset("runs/slate_general_stream/summa_inputs/attributes.nc")
area = float(at.HRUarea.sum())
q = series("USGS_15564879_daily_flow.nc", "q_obs") * 86400 / area * 1000  # mm/day
sn, sw = series("snotel_958_swe.nc", "swe_obs"), series("slatecreek_sweml_swe.nc", "swe_obs")
print(f"basin {area/1e6:.0f} km2")
print(" WY  Apr-Jun runoff  Oct-Sep runoff  SNOTEL peak  SWEML peak   (mm)")
rows = []
for wy in range(2006, 2027):
    spr = q[f"{wy}-04-01":f"{wy}-06-30"]
    ann = q[f"{wy-1}-10-01":f"{wy}-09-30"]
    a = spr.sum() if spr.notna().sum() > 85 else np.nan
    b = ann.sum() if ann.notna().sum() > 360 else np.nan
    p1 = sn[f"{wy-1}-10-01":f"{wy}-07-31"].max(); p2 = sw[f"{wy-1}-10-01":f"{wy}-07-31"].max()
    rows.append((wy, a, b, p1, p2))
    print(f"{wy} {a:10.0f} {b:15.0f} {p1:12.0f} {p2:11.0f}")
r = pd.DataFrame(rows, columns=["wy", "spring", "annual", "snotel", "sweml"]).dropna(subset=["spring"])
print("means:", r.mean().round(0).to_dict())
for k in ("snotel", "sweml"):
    ok = r[["spring", k]].dropna()
    print(f"{k}: spring runoff / peak SWE {ok.spring.sum()/ok[k].sum():.2f}, interannual r {ok.spring.corr(ok[k]):.2f} (n={len(ok)})")
