#!/usr/bin/env python3
"""NRCS SNOTEL (daily) and snow-course (monthly) records in or near Salcha and Matanuska, WY2005-2026, as AWDB JSON.

    python scratch/2026-12-16/fetch_nrcs_stations.py
writes data/domain_<basin>/observations/stations/nrcs_<triplet>.json (':' as '_').
"""

import json
import os
import time
import urllib.request

API = ("https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/data?stationTriplets={t}&elements={e}"
       "&duration={d}&beginDate=2004-10-01&endDate=2026-09-30&periodRef=END&returnFlags=true")
DAILY = "WTEQ,SNWD,PREC,PRCP,TOBS,TAVG,TMAX,TMIN"
COURSE = "WTEQ,SNWD"
STATIONS = {"Salcha": ["45P02:AK:SNOW", "951:AK:SNTL", "45P03:AK:SNOW", "952:AK:SNTL"],
            "Matanuska": ["47M02:AK:SNOW", "49M27:AK:SNOW", "1264:AK:SNTLT", "47N02:AK:SNOW", "641:AK:SNTL",
                          "2044:AK:SNTL", "953:AK:SNTL"]}

for basin, triplets in STATIONS.items():
    out = os.path.join("data", f"domain_{basin}", "observations", "stations")
    os.makedirs(out, exist_ok=True)
    for t in triplets:
        course = t.endswith(":SNOW")
        url = API.format(t=t, e=COURSE if course else DAILY, d="MONTHLY" if course else "DAILY")
        for k in range(5):
            try:
                with urllib.request.urlopen(url, timeout=300) as r:
                    data = json.load(r)
                break
            except OSError as err:
                print(t, "retry", err); time.sleep(20)
        path = os.path.join(out, f"nrcs_{t.replace(':', '_')}.json")
        json.dump(data, open(path, "w"))
        n = {d["stationElement"]["elementCode"]: len(d.get("values", [])) for s in data for d in s.get("data", [])}
        print(basin, t, n)
