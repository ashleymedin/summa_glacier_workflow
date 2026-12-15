#!/usr/bin/env python3
"""SWEML against Alaska SNOTEL: per-station amount, spread and correlation, then pooled SWEML->SNOTEL mappings
fitted without each station in turn (leave one out), scored at the held-out station. Writes pairs.csv for later fits."""
import glob, os
import numpy as np, pandas as pd, xarray as xr
D = "data/external/SNOTEL_AK"
st = pd.read_csv(f"{D}/stations.csv"); st["id"] = st.triplet.str.split(":").str[0].astype(int)
sw = xr.open_mfdataset(sorted(glob.glob("data/external/SWEML/SWEML_AKCA_*.nc")), combine="by_coords").swe
rows = []
for _, s in st.iterrows():
    f = f"{D}/{s.id}.csv"
    if not os.path.exists(f):
        continue
    o = pd.read_csv(f, parse_dates=["date"]).set_index("date").swe_mm
    m = sw.sel(lat=s.lat, lon=s.lon, method="nearest")
    if abs(float(m.lat) - s.lat) > 0.13 or abs(float(m.lon) - s.lon) > 0.13:
        continue
    m = m.to_series(); m.index = pd.to_datetime(m.index).normalize()
    p = pd.concat([o.rename("obs"), m.rename("sweml")], axis=1).dropna()
    p = p[(p.index >= "2004-10-01")]
    if len(p) < 365 * 3 or p.sweml.max() <= 0:
        continue
    p["id"] = s.id; p["elev_m"] = s.elev_ft * 0.3048; p["lat"] = s.lat
    rows.append(p)
P = pd.concat(rows); P.index.name = "date"
P.to_csv("scratch/2026-12-15/sweml_fix/pairs.csv")
fa = P.index.month.isin([2, 3, 4])

def stats(o, m):
    return dict(ratio=m.mean() / o.mean(), sd=m.std() / o.std(), r=np.corrcoef(o, m)[0, 1],
                kge=1 - np.sqrt((np.corrcoef(o, m)[0, 1] - 1) ** 2 + (m.std() / o.std() - 1) ** 2 + (m.mean() / o.mean() - 1) ** 2))
print("per station, Feb-Apr daily (SWEML vs SNOTEL):")
S = []
for i, g in P[fa].groupby("id"):
    if g.obs.mean() <= 0: continue
    S.append(dict(id=i, elev=g.elev_m.iloc[0], lat=g.lat.iloc[0], n=len(g), obs=g.obs.mean(), sweml=g.sweml.mean(), **stats(g.obs, g.sweml)))
S = pd.DataFrame(S).set_index("id").sort_values("obs")
print(S.round(2).to_string())
print("\nmedian ratio %.2f, sd ratio %.2f, r %.2f; stations with ratio>1: %d of %d" % (S.ratio.median(), S.sd.median(), S.r.median(), (S.ratio > 1).sum(), len(S)))
print("ratio vs station obs mean (log-log slope): %.2f" % np.polyfit(np.log(S.obs), np.log(S.ratio), 1)[0])
print("ratio vs elevation corr %.2f, vs lat corr %.2f" % (np.corrcoef(S.elev, S.ratio)[0, 1], np.corrcoef(S.lat, S.ratio)[0, 1]))
