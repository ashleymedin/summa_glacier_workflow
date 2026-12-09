#!/usr/bin/env python3
"""Fetch Coldfoot SNOTEL 958 daily snow depth, air temperature and soil temperature (2, 8, 20 in) to csv (SI units)."""
import csv, json, urllib.parse, urllib.request

AWDB = "https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1"
ELEMS = {"SNWD": "snwd_in", "TAVG": "tavg_F", "STO:-2": "sto2_F", "STO:-8": "sto8_F", "STO:-20": "sto20_F", "WTEQ": "wteq_in"}
q = urllib.parse.urlencode({"stationTriplets": "958:AK:SNTL", "elements": ",".join(ELEMS), "duration": "DAILY",
                            "beginDate": "2006-10-01", "endDate": "2026-09-30", "returnFlags": "false"})
rows = {}
with urllib.request.urlopen(f"{AWDB}/data?{q}") as r:
    for blk in json.load(r):
        for d in blk["data"]:
            e = d["stationElement"]; key = e["elementCode"] + (f":{int(e['heightDepth'])}" if e.get("heightDepth") else "")
            for v in d["values"]:
                rows.setdefault(v["date"][:10], {})[ELEMS[key]] = v.get("value")
with open("snotel958_daily.csv", "w", newline="") as f:
    w = csv.writer(f); cols = list(ELEMS.values()); w.writerow(["date"] + cols)
    for d in sorted(rows): w.writerow([d] + [rows[d].get(c, "") for c in cols])
print(len(rows), "days")
