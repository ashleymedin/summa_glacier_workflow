#!/usr/bin/env python3
"""Jun 15-Sep 30 rain (mm) and July wet-day share at SNOTEL 958, Bettles and Chandalar Lake (ISD), and Slate's ERA5 basin mean."""
import glob, json, os
import netCDF4 as nc, numpy as np, pandas as pd
WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
j = json.load(open(f"{WF}/data/domain_SlateCreek/observations/snotel/coldfoot_958_daily.json"))[0]["data"]
el = next(e for e in j if e["stationElement"]["elementCode"] == "PRCP")
sn = pd.Series({pd.Timestamp(v["date"]): v.get("value", np.nan) for v in el["values"]}) * 25.4
def isd(name, elev):
    df = pd.concat(pd.read_csv(f) for f in sorted(glob.glob(f"{os.path.dirname(__file__)}/{elev}/LVL2/{name}_*.csv")))
    t = pd.to_datetime(df.UTC_time) - pd.Timedelta(hours=9)
    s = pd.Series(df.Precip_Incremental.values, index=t)
    n = s.resample("D").count()
    return s.resample("D").sum().where(n >= 20)  # a day missing reports is missing
parts = []
for f in sorted(glob.glob(f"{WF}/runs/slate_stream_kfix/forcing/*.nc")):
    with nc.Dataset(f) as d:
        t = pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False))
        parts.append(pd.Series(np.asarray(d["pptrate"][:]).mean(axis=1) * 3600, index=t))
era = pd.concat(parts).resample("D").sum()
src = {"snotel958": sn, "bettles": isd("bettles", 193), "chandalar": isd("chandalar_lake", 578), "era5": era}
rows = []
for y in range(2006, 2012):
    r = {"year": y}
    for k, s in src.items():
        w = s[f"{y}-06-15":f"{y}-09-30"]
        r[k] = round(w.sum()) if w.count() > 0.9 * len(pd.date_range(f"{y}-06-15", f"{y}-09-30")) else np.nan
        jul = s[f"{y}-07-01":f"{y}-07-31"].dropna()
        r[k + "_julwet"] = round((jul > 0.25).mean(), 2) if len(jul) > 25 else np.nan
    rows.append(r)
print(pd.DataFrame(rows).set_index("year").to_string())
