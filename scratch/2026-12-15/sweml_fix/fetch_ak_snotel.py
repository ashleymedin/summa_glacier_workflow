#!/usr/bin/env python3
"""Daily SWE (mm) of every Alaska SNOTEL station, Oct 2004 - Dec 2020 (SWEML's span), from NRCS AWDB, to data/external/SNOTEL_AK."""
import csv, json, os, time, urllib.error, urllib.parse, urllib.request
A = "https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1"
OUT = "data/external/SNOTEL_AK"
os.makedirs(OUT, exist_ok=True)
st = json.load(urllib.request.urlopen(f"{A}/stations?" + urllib.parse.urlencode({"stationTriplets": "*:AK:SNTL"})))
st = [s for s in st if s.get("beginDate", "9999")[:10] <= "2019-10-01" and s.get("endDate", "")[:10] >= "2006-10-01"]
with open(f"{OUT}/stations.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["triplet", "name", "elev_ft", "lat", "lon"])
    for s in st:
        w.writerow([s["stationTriplet"], s["name"], s["elevation"], s["latitude"], s["longitude"]])
for s in st:
    t = s["stationTriplet"]; fn = f"{OUT}/{t.split(':')[0]}.csv"
    if os.path.exists(fn):
        continue
    q = urllib.parse.urlencode({"stationTriplets": t, "elements": "WTEQ", "duration": "DAILY", "beginDate": "2004-10-01",
                                "endDate": "2020-12-31", "periodRef": "END", "returnFlags": "false"})
    try:
        v = json.load(urllib.request.urlopen(f"{A}/data?{q}"))[0]["data"][0]["values"]
    except (IndexError, KeyError, urllib.error.HTTPError):
        print("no WTEQ", t); continue
    with open(fn, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["date", "swe_mm"])
        for x in v:
            w.writerow([x["date"][:10], "" if x.get("value") is None else round(x["value"] * 25.4, 1)])
    print(t, s["name"], len(v)); time.sleep(0.3)
