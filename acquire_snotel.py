#!/usr/bin/env python3
"""Fetch a SNOTEL station's daily snow water equivalent and write it as a SUMMA calibration observation file.

The source is the NRCS AWDB REST service (no login). SWE is converted from inches to kg m-2 (mm). Each value is
the station's standard-time day, stamped at its end on the UTC clock the forcing is on. It compares
with SUMMA's scalarSWE at the one HRU the station stands for (a calibration target's spatial_id).

    ./acquire_snotel.py --station 958:AK:SNTL --start 2004-10-01 --end 2026-09-30 --utc-offset -9 \\
        data/domain_SlateCreek/observations/calibration/snotel_958_swe.nc

SNOTEL sites sit in clearings, so a forested HRU that stands for one keeps less snow than the gauge.
"""

import argparse
import datetime as dt
import json
import urllib.parse
import urllib.request

import numpy as np

from observation_netcdf import write_observations

AWDB = "https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1"
INCH = 25.4


def fetch(station, start, end):
    q = urllib.parse.urlencode({"stationTriplets": station, "elements": "WTEQ", "duration": "DAILY",
                                "beginDate": start, "endDate": end, "periodRef": "END", "returnFlags": "false"})
    with urllib.request.urlopen(f"{AWDB}/data?{q}") as r:
        values = json.load(r)[0]["data"][0]["values"]
    return {dt.date.fromisoformat(v["date"][:10]): v.get("value") for v in values}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--station", required=True, help="AWDB station triplet, e.g. 958:AK:SNTL")
    p.add_argument("--start", required=True)
    p.add_argument("--end", required=True)
    p.add_argument("--utc-offset", type=float, required=True, help="station's standard time, hours from UTC")
    p.add_argument("output")
    a = p.parse_args()

    swe = fetch(a.station, a.start, a.end)
    with urllib.request.urlopen(f"{AWDB}/stations?{urllib.parse.urlencode({'stationTriplets': a.station})}") as r:
        meta = json.load(r)[0]
    days = sorted(swe)
    starts = [dt.datetime.combine(d, dt.time()) + dt.timedelta(hours=-a.utc_offset) for d in days]
    ends = [s + dt.timedelta(days=1) for s in starts]
    values = [swe[d] * INCH if swe[d] is not None else np.nan for d in days]
    write_observations(
        a.output, starts, ends, values, varname="swe_obs", units="kg m-2", long_name="SNOTEL snow water equivalent",
        attrs={"title": "SNOTEL snow water equivalent, for SUMMA calibration",
               "source": f"NRCS AWDB {a.station} {meta.get('name', '')}, {meta.get('elevation', '')} ft, "
                         f"{meta.get('latitude', '')}N {meta.get('longitude', '')}E, element WTEQ",
               "comment": f"Daily values over the station's standard-time days (UTC{a.utc_offset:+g}), on a clock at UTC+0, "
                          "each stamped at the end of its day.",
               "history": f"created {dt.date.today()} by acquire_snotel.py"},
        time_zone="UTC+0")
    print(f"{a.output}: {np.isfinite(values).sum()} of {len(days)} days, {meta.get('name', a.station)}")


if __name__ == "__main__":
    main()
