#!/usr/bin/env python3
"""Forcing air temperature against SNOTEL daily means (station days, UTC-9), by month, WY2006-15: air_bias.py"""
import glob, json, re
import pandas as pd, xarray as xr
S = [("Slate raw", "data/domain_SlateCreek/forcing/SUMMA_input", "runs/slate_added", 7, "data/domain_SlateCreek/observations/snotel/coldfoot_958_daily.json", 326),
     ("Salcha 951", "data/domain_SalchaValley/forcing/SUMMA_input", "runs/salcha_general_valley", 10, "data/domain_SalchaValley/observations/stations/nrcs_951_AK_SNTL.json", 475),
     ("Salcha 952", "data/domain_SalchaValley/forcing/SUMMA_input", "runs/salcha_general_valley", 2, "data/domain_SalchaValley/observations/stations/nrcs_952_AK_SNTL.json", 850)]
out = {}
for name, folder, case, hru, js, zs in S:
    a = xr.open_dataset(f"{case}/summa_inputs/attributes.nc"); i = list(a.hruId.values).index(hru)
    q = []
    for f in sorted(glob.glob(folder + "/*.nc")):
        m = re.search(r"(20\d\d)-?(\d\d)", f.split("/")[-1])
        if m and (2005, 10) <= (int(m[1]), int(m[2])) <= (2015, 9):
            d = xr.open_dataset(f); q.append(pd.Series(d.airtemp.values[:, i] - 273.16, pd.to_datetime(d.time.values) - pd.Timedelta(hours=9.5)))
    q = pd.concat(q).resample("D").mean()
    j = json.load(open(js)); j = j if isinstance(j, list) else [j]
    e = [e for e in j[0]["data"] if e["stationElement"]["elementCode"] == "TAVG"][0]
    o = (pd.Series({pd.Timestamp(x["date"]): x.get("value") for x in e["values"]}, dtype=float) - 32) / 1.8
    x = pd.concat([q, o.where(o.between(-55, 35))], axis=1, sort=True).dropna(); b = x[0] - x[1]
    mb = b.groupby(b.index.month).mean(); mb["year"] = mb.mean(); mb["HRU-station m"] = float(a.elevation[i]) - zs; mb["days"] = len(b); mb["slope/K colder"] = x[0].cov(x[1]) / x[1].var(); out[name] = mb
print(pd.DataFrame(out).round(2).T.to_string())
