#!/usr/bin/env python3
"""Effective snow conductivity at Coldfoot SNOTEL 958 from winter soil temperature, snow depth and air temperature.

Upward surface soil flux = ks (T20-T2)/dz - C dz_s dT/dt (storage over the top 0.25 m); k_snow = flux D / (T2 - Tair) on 7-day means.
Soil conductivity ks and heat capacity C are assumed (not measured), so results are given over a range.
"""
import numpy as np, pandas as pd

d = pd.read_csv("snotel958_daily.csv", parse_dates=["date"], index_col="date")
F2C = lambda f: (f - 32) / 1.8
d["D"] = d.snwd_in * 0.0254
d["Ta"] = F2C(d.tavg_F)
for k in ("sto2", "sto8", "sto20"): d[k] = F2C(d[k + "_F"])
d["rho"] = 1000 * d.wteq_in / d.snwd_in.where(d.snwd_in >= 4)
w = d.resample("7D").mean(numeric_only=True)
z2, z20 = 0.0508, 0.508
dTdt20 = ((w.sto2 + w.sto8 + w.sto20) / 3).diff(2).shift(-1) / (14 * 86400)

def ksnow(ks, C):
    g = ks * (w.sto20 - w.sto2) / (z20 - z2) - C * 0.25 * dTdt20          # upward flux; storage over the top 0.25 m
    return g * w.D / (w.sto2 - w.Ta)

m = (w.index.month.isin([12, 1, 2, 3])) & (w.D >= 0.25) & ((w.sto2 - w.Ta) > 10) & (w.sto2 < -0.5) & (w.sto20 < -0.5)
rows = []
for ks in (0.6, 1.0, 1.6):
    for C in (1.5e6, 2.5e6):
        k = ksnow(ks, C)[m]
        rows.append((ks, C, k.median(), k.quantile(.25), k.quantile(.75), (ksnow(ks, C)[m].dropna() > 0).sum()))
print("windows used:", int(m.sum()), "mean depth %.2f m, mean rho %.0f kg/m3" % (w.D[m].mean(), w.rho[m].mean()))
print(pd.DataFrame(rows, columns=["ks", "C", "k_med", "q25", "q75", "n_pos"]).round(3).to_string(index=False))
rho = w.rho[m] / 1000
print("Sturm 1997 k at observed density: median %.3f" % (0.138 - 1.01 * rho + 3.233 * rho**2).median())
print("per-winter median (ks 1.0, C 2e6):")
k = ksnow(1.0, 2e6)[m]
print(k.groupby(k.index.year + (k.index.month > 6)).agg(["median", "count"]).round(3).T.to_string())
