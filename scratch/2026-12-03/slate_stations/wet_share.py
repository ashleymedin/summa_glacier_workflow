#!/usr/bin/env python3
"""Wet-day shares by month, WY2006-2011: SNOTEL 958 (0.1 in steps) against ERA5 basin mean at 2.54 mm, Bettles (0.01 in) against ERA5 at 0.25 mm."""
import glob, json, os
import netCDF4 as nc, numpy as np, pandas as pd
WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
j = json.load(open(f"{WF}/data/domain_SlateCreek/observations/snotel/coldfoot_958_daily.json"))[0]["data"]
el = next(e for e in j if e["stationElement"]["elementCode"] == "PRCP")
sn = pd.Series({pd.Timestamp(v["date"]): v.get("value", np.nan) for v in el["values"]}) * 25.4
df = pd.concat(pd.read_csv(f) for f in sorted(glob.glob(f"{os.path.dirname(__file__)}/193/LVL2/bettles_*.csv")))
t = pd.to_datetime(df.UTC_time) - pd.Timedelta(hours=10)
b = pd.Series(df.Precip_Incremental.values, index=t); n = b.resample("D").count(); bet = b.resample("D").sum().where(n >= 20)
parts = []
for f in sorted(glob.glob(f"{WF}/runs/slate_stream_kfix/forcing/*.nc")):
    with nc.Dataset(f) as d:
        tt = pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False))
        parts.append(pd.Series(np.asarray(d["pptrate"][:]).mean(axis=1) * 3600, index=tt - pd.Timedelta(hours=10)))
era = pd.concat(parts).resample("D").sum()
w = lambda s, thr, m: round(float((s[(s.index.month == m) & (s.index.year >= 2006) & (s.index.year <= 2011)].dropna() >= thr).mean()), 2)
print("month  snotel>=2.54  era5>=2.54  bettles>=0.25  era5>=0.25")
for m in range(1, 13):
    print(f"{m:5d}  {w(sn, 2.5, m):11.2f}  {w(era, 2.54, m):10.2f}  {w(bet, 0.25, m):13.2f}  {w(era, 0.25, m):10.2f}")
