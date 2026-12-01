#!/usr/bin/env python3
"""Coldfoot SNOTEL 958 daily precipitation (PRCP, mm) and mean air temperature (TAVG, C), WY2005-2011, to snotel_958_prcp_tavg.csv here."""
import datetime as dt
import json
import os
import sys
import urllib.parse
import urllib.request

import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))
from acquire_snotel import AWDB, INCH

cols = {}
for el in ("PRCP", "TAVG"):
    q = urllib.parse.urlencode({"stationTriplets": "958:AK:SNTL", "elements": el, "duration": "DAILY", "beginDate": "2004-10-01",
                                "endDate": "2011-12-31", "periodRef": "END", "returnFlags": "false"})
    with urllib.request.urlopen(f"{AWDB}/data?{q}") as r:
        v = json.load(r)[0]["data"][0]["values"]
    s = pd.Series({dt.date.fromisoformat(x["date"][:10]): x.get("value") for x in v}, dtype=float)
    cols[el] = s * INCH if el == "PRCP" else (s - 32) * 5 / 9
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snotel_958_prcp_tavg.csv")
pd.DataFrame(cols).to_csv(out)
print(out, pd.DataFrame(cols).describe().round(2).to_string())
