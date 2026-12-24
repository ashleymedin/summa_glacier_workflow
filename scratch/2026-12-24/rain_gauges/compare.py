#!/usr/bin/env python3
"""Forcing precipitation over gauge catch (no undercatch correction) near the Slate, Matanuska and Salcha basins, on common days: the mean of the three nearest HRUs, weighted by distance and height; by month, May-Sep and year: compare.py"""
import csv, glob, json; from concurrent.futures import ProcessPoolExecutor
import netCDF4 as n, numpy as np, pandas as pd
D = {"SlateCreekValley": [("Coldfoot 958", "data/domain_SlateCreek/observations/snotel/coldfoot_958_daily.json", 67.2533, -150.183, 326)],
     "MatanuskaValley": [("Palmer airport", "iem_asos_daily_PAAQ.csv", 61.595, -149.089, 74), ("Spring Creek 2044", "nrcs_2044_AK_SNTL.json", 61.6565, -149.1293, 180), ("Frostbite Bottom 641", "nrcs_641_AK_SNTL.json", 61.747, -149.2677, 820), ("953", "nrcs_953_AK_SNTL.json", np.nan, np.nan, np.nan)],
     "SalchaValley": [("Eielson airport", "iem_asos_daily_PAEI.csv", 64.666, -147.10, 167), ("Teuchet Creek 951", "nrcs_951_AK_SNTL.json", 64.9476, -145.5208, 475), ("Upper Chena 952", "nrcs_952_AK_SNTL.json", 65.0985, -144.9332, 850)]}
def read(d, f):
    f = f if "/" in f else f"data/domain_{d}/observations/stations/{f}"
    if f.endswith("csv"): x = pd.read_csv(f, parse_dates=["day"]).set_index("day"); return pd.to_numeric(x.precip_in, errors="coerce") * 25.4
    e = {q["stationElement"]["elementCode"]: q["values"] for q in json.load(open(f))[0]["data"]}["PRCP"]; return pd.Series({pd.Timestamp(v["date"]): v.get("value") for v in e}, dtype=float) * 25.4
def day(f):
    with n.Dataset(f) as d: t = pd.to_datetime(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)) - pd.Timedelta("9h"); return pd.DataFrame(np.ma.filled(d["pptrate"][:].astype(float), 0) * 3600, index=t).groupby(lambda i: i.normalize()).sum()
def basin(d):
    P = pd.concat([day(f) for f in sorted(glob.glob(f"data/domain_{d}/forcing/SUMMA_input/*.nc"))]).groupby(level=0).sum(); a = n.Dataset(f"data/domain_{d}/settings/SUMMA/attributes.nc"); la, lo, z, ar = (np.array(a[v][:], float) for v in ("latitude", "longitude", "elevation", "HRUarea")); out = [f"== {d}: basin forcing {(P @ ar / ar.sum()).mean() * 365.25:.0f} mm/yr"]
    for nm, f, y, x, h in D[d]:
        if np.isnan(y): continue
        g = read(d, f); s = np.hypot(np.hypot(111 * (la - y), 111 * np.cos(np.radians(y)) * (lo - x)), (z - h) / 50); k = np.argsort(s)[:3]; w = 1 / (s[k] + 1); J = pd.DataFrame({"g": g, "p": (P[k] * w).sum(1) / w.sum()}).dropna(); J = J[J.g < 200]
        m = J.groupby(J.index.month).sum(); u = J[J.index.month.isin([5, 6, 7, 8, 9])].sum(); mo = J.resample("MS").sum(); mo = mo[mo.index.month.isin([5, 6, 7, 8, 9])]
        out.append(f"{nm:21s} {h:4.0f} m, HRUs {z[k].round().astype(int).tolist()} {s[k][0]:.0f}+ km, {len(J)} days {J.index[0].year}-{J.index[-1].year}: gauge {J.g.mean() * 365.25:.0f} mm/yr | forcing/gauge year {J.p.sum() / J.g.sum():.2f}, May-Sep {u.p / u.g:.2f}, monthly r {mo.corr().iloc[0, 1]:.2f} | by month {(m.p / m.g).round(2).tolist()}")
    return "\n".join(out)
if __name__ == "__main__":
    with ProcessPoolExecutor(3) as x: print("\n".join(x.map(basin, D)))
