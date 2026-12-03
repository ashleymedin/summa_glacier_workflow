#!/usr/bin/env python3
"""June rain against Slate's June gauge rises, 2006-2011: half-month totals of ERA5 basin mean, SNOTEL 958 and Bettles (mm), and each
gauge rise of over 20% in a day with the rain of that day and the two before, and the model's response.

    june_rain.py <case>:<rerun>:<sample suffix>
"""
import glob, json, os, sys
import netCDF4 as nc, numpy as np, pandas as pd
WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, WF)
from plot_slate_runs import aligned
case, run, lab = sys.argv[1].split(":")
j = json.load(open(f"{WF}/data/domain_SlateCreek/observations/snotel/coldfoot_958_daily.json"))[0]["data"]
el = next(e for e in j if e["stationElement"]["elementCode"] == "PRCP")
sn = pd.Series({pd.Timestamp(v["date"]): v.get("value", np.nan) for v in el["values"]}) * 25.4
df = pd.concat(pd.read_csv(f) for f in sorted(glob.glob(f"{WF}/data/domain_SlateCreek/observations/stations/193/LVL2/bettles_*.csv")))
t = pd.to_datetime(df.UTC_time) - pd.Timedelta(hours=10)
b = pd.Series(df.Precip_Incremental.values, index=t); n = b.resample("D").count(); bet = b.resample("D").sum().where(n >= 20)
parts = []
for f in sorted(glob.glob(f"{WF}/runs/{case}/forcing/*_200[5-9]*.nc") + glob.glob(f"{WF}/runs/{case}/forcing/*_201[01]*.nc")):
    with nc.Dataset(f) as d:
        tt = pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False))
        parts.append(pd.Series(np.asarray(d["pptrate"][:]).mean(axis=1) * 3600, index=tt - pd.Timedelta(hours=10)))
era = pd.concat(parts).resample("D").sum()
q = aligned(case, run, lab)["discharge"]; q.index = pd.DatetimeIndex(q.index).normalize()
x = pd.DataFrame({"era5": era, "snotel": sn, "bettles": bet, "Qobs": q.obs, "Qsim": q.sim})
x = x[(x.index.month.isin([5, 6, 7])) & (x.index.year >= 2006) & (x.index.year <= 2011)]
x["hm"] = [f"{i.month:02d}{'a' if i.day <= 15 else 'b'}" for i in x.index]
y = x[x.hm.isin(["06a", "06b", "07a"])]
print(y.groupby([y.index.year, "hm"])[["era5", "snotel", "bettles"]].sum(min_count=10).unstack().round(0).to_string())
x["rain3"] = x.era5.rolling(3).sum(); x["sn3"] = x.snotel.rolling(3).sum(); x["bet3"] = x.bettles.rolling(3).sum()
r = x.Qobs / x.Qobs.shift(1)
ev = x[(r > 1.2) & x.index.month.isin([6, 7]) & ((x.index.month == 6) | (x.index.day <= 15))]
ev = ev.assign(Qobs0=x.Qobs.shift(1)[ev.index], Qsim0=x.Qsim.shift(1)[ev.index])
print("\nGauge rises >20%/day, 1 Jun-15 Jul (3-day rain, mm):")
print(ev[["Qobs0", "Qobs", "Qsim0", "Qsim", "rain3", "sn3", "bet3"]].round(2).to_string())
