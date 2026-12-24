#!/usr/bin/env python3
"""Rain with height from gauges alone. Gulkana: the 1725 m gauge over the 1480 m one on common hours, undercatch-corrected (SA), all and above 2 C. Wolverine: the 990 m gauge's corrected monthly catch over nearby SNOTELs' (uncorrected), May-September: gauges.py"""
import json, os, sys, urllib.request; import numpy as np, pandas as pd
W = os.path.abspath(f"{os.path.dirname(os.path.abspath(__file__))}/../../.."); sys.path.insert(0, W); import correct_forcing_to_station as c  # noqa: E402
def series(d, z):
    s = c.read_station(f"{W}/data/domain_{d}/observations/stations/{z}"); h = sorted(set(s["PR"]) & set(s["U"]) & set(s["T"])); p, u, t = (np.array([s[v][x] for x in h], float) for v in ("PR", "U", "T")); k = np.isfinite(p) & np.isfinite(u) & np.isfinite(t)
    return pd.DataFrame({"raw": p[k], "p": p[k] / c.catch_efficiency(u[k], t[k], "SA"), "t": t[k]}, index=pd.to_datetime([c.EPOCH.replace(tzinfo=None) + pd.Timedelta(hours=int(x)) for x in np.array(h)[k]]))
a, b = series("Gulkana", 1480), series("Gulkana", 1725); J = a.join(b, lsuffix="_lo", rsuffix="_hi", how="inner"); warm = (J.t_lo > 275.15 if J.t_lo.mean() > 100 else J.t_lo > 2)
for nm, K in (("all hours", J), ("above 2 C", J[warm]), ("Jun-Aug above 2 C", J[warm & J.index.month.isin([6, 7, 8])])):
    r = K.p_hi.sum() / K.p_lo.sum(); y = K.groupby(K.index.year)[["p_lo", "p_hi"]].sum(); y = y[y.p_lo > 50]; print(f"Gulkana 1725/1480 m {nm}: {len(K)} h, corrected {K.p_lo.sum():.0f} / {K.p_hi.sum():.0f} mm, ratio {r:.2f} (as caught {K.raw_hi.sum() / K.raw_lo.sum():.2f}), gradient {(r - 1) / 245:.5f} m-1; by year {(y.p_hi / y.p_lo).round(2).to_dict()}")
w = series("Wolverine", 990); M = w.p.resample("D").sum(min_count=20); print(f"Wolverine 990 m May-Sep days {M[M.index.month.isin(range(5, 10))].count()}, catch {w.raw.sum() / w.p.sum():.2f}")
for s, nm, z in ((956, "Grandview", 326), (964, "Grouse Creek Divide", 219), (959, "Cooper Lake", 351), (954, "Turnagain Pass", 567), (1103, "Mt. Alyeska", 457), (1092, "Exit Glacier", 110)):
    f = f"{W}/data/external/SNOTEL_AK/prec_{s}.json"
    if not os.path.exists(f): open(f, "wb").write(urllib.request.urlopen(f"https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/data?stationTriplets={s}:AK:SNTL&elements=PRCPSA&duration=DAILY&beginDate=2004-10-01&endDate=2026-09-30", timeout=60).read())
    q = pd.Series({pd.Timestamp(v["date"]): v.get("value") for v in json.load(open(f))[0]["data"][0]["values"]}, dtype=float) * 25.4; K = pd.concat([M.rename("w"), q.rename("s")], axis=1).dropna(); K = K[K.index.month.isin(range(5, 10))]; print(f"  990 m / {nm} {z} m: {len(K)} days, {K.w.sum() / K.s.sum():.2f} (as caught at 990 m {w.raw.resample('D').sum(min_count=20).reindex(K.index).sum() / K.s.sum():.2f}), daily r {K.corr().iloc[0, 1]:.2f}")
