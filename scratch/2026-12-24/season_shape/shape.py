#!/usr/bin/env python3
"""Has the season of the gauged stream temperature changed shape, or only its level? Theil-Sen trend of each month's mean (months with
at least 20 days), and of each month's departure from that year's June-September mean: shape.py > shape.txt"""
import netCDF4 as nc, numpy as np, pandas as pd
from scipy.stats import theilslopes, kendalltau
W = __file__.rsplit("/scratch/", 1)[0]
def read(p):
    with nc.Dataset(p) as d:
        t = d["time"]; n = [k for k in d.variables if d[k].dtype.kind == "f" and "time" in d[k].dimensions and k != "time"][0]
        x = np.ma.filled(d[n][:].astype(float), np.nan).squeeze(); x[x < -900] = np.nan
        i = pd.to_datetime([str(v) for v in nc.num2date(t[:], t.units, getattr(t, "calendar", "standard"))])
        return pd.Series(x - 273.15 if np.nanmean(x) > 100 else x, i).resample("D").mean()
def table(s, name):
    m = s.resample("MS").agg(["mean", "count"]); m = m[m["count"] >= 20]["mean"]; p = m.groupby([m.index.year, m.index.month]).first().unstack()
    full = p.dropna(subset=[6, 7, 8, 9]); d = full.sub(full[[6, 7, 8, 9]].mean(axis=1), axis=0)
    print(f"\n{name}: {s.first_valid_index().date()} to {s.last_valid_index().date()}\n" + p.round(2).to_string())
    for lab, q in (("level", p), ("shape: month less that year's Jun-Sep mean", d)):
        print(f"  {lab}: K per decade (p, years)")
        for k in q:
            v = q[k].dropna()
            if len(v) >= 5: print(f"    {k:2d}  {10*theilslopes(v, v.index)[0]:+5.2f}  (p {kendalltau(v.index, v)[1]:.2f}, n {len(v)})")
    v = full[[6, 7, 8, 9]].mean(axis=1); print(f"  Jun-Sep mean: {10*theilslopes(v, v.index)[0]:+.2f} K per decade (p {kendalltau(v.index, v)[1]:.2f}, n {len(v)})")
table(read(W + "/data/domain_Wolverine/observations/calibration/USGS_15236900_daily_temperature.nc"), "Wolverine gauge")
table(read(W + "/data/domain_LemonCreek_grus/observations/calibration/USGS_15052000_daily_temperature.nc"), "Lemon Creek gauge")
