#!/usr/bin/env python3
"""acquire_snotel.py's file for station 951 from the record already in observations/stations, when AWDB is out of reach.  snotel_from_disk.py AWDB_STATIONS_JSON"""
import io, json, os, sys
WF = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")); sys.path.insert(0, WF); os.chdir(WF)
import acquire_snotel as s
rec = json.load(open("data/domain_SalchaValley/observations/stations/nrcs_951_AK_SNTL.json"))
rec = [{"data": [e for e in rec[0]["data"] if e["stationElement"]["elementCode"] == "WTEQ"]}]
meta = [m for m in json.load(open(sys.argv[1])) if m["stationTriplet"] == "951:AK:SNTL"]
s.urllib.request.urlopen = lambda u: io.BytesIO(json.dumps(meta if "/stations?" in u else rec).encode())
sys.argv = ["acquire_snotel.py", "--station", "951:AK:SNTL", "--start", "2004-10-01", "--end", "2026-09-30", "--utc-offset", "-9",
            "data/domain_SalchaValley/observations/calibration/snotel_951_swe.nc"]
s.main()
