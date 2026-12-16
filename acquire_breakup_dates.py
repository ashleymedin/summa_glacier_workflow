#!/usr/bin/env python3
"""River-ice breakup dates at a USGS gauge, per water year, as calibration targets for the stream ice run.

Two sources, one row per water year in <domain>/observations/breakup/breakup_dates.csv:
  usgs_ice_start, usgs_ice_end   first and last day of the winter run of daily flows the USGS marks estimated ('e'),
                                 the run that holds 15 Jan, gaps of up to --gap days bridged; usgs_ice_end is the ice-off proxy
  n_e                            estimated days in that run
  aprfc_<id>                     breakup date at each APRFC breakup-database location given (empty where none)
The raw USGS daily values (NWIS rdb, with qualifiers) and the APRFC records are kept beside it.

    ./acquire_breakup_dates.py data/domain_Salcha 15484000 --aprfc 372 497
    ./acquire_breakup_dates.py data/domain_Matanuska 15284000 --aprfc 169 168
"""

import argparse
import datetime as dt
import http.client
import json
import os
import time
import urllib.request

import pandas as pd

NWIS = ("https://waterservices.usgs.gov/nwis/dv/?format=rdb&sites={site}&parameterCd=00060"
        "&startDT={first}&endDT={last}")
APRFC = "https://www.weather.gov/source/aprfc/breakupData.json"


def fetch(url, path, tries=5):
    """url's body, saved to path; a read cut short is tried again."""
    for t in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=300) as r:
                body = r.read()
            break
        except (http.client.IncompleteRead, OSError):
            if t == tries - 1:
                raise
            time.sleep(30)
    with open(path, "wb") as f:
        f.write(body)
    return body.decode()


def estimated_days(rdb):
    """Daily series, True where the value carries the 'e' qualifier."""
    rows = [l.split("\t") for l in rdb.splitlines() if l and not l.startswith("#")][2:]
    s = pd.Series({pd.Timestamp(r[2]): "e" in r[4].split(":") for r in rows})
    return s.reindex(pd.date_range(s.index[0], s.index[-1]), fill_value=False)


def winter_run(e, wy, gap):
    """First day, last day and count of the estimated run through 15 Jan of water year wy, or None."""
    w = e[f"{wy - 1}-10-01":f"{wy}-09-30"]
    days = w.index[w.values]
    mid = pd.Timestamp(f"{wy}-01-15")
    if len(days) == 0:
        return None
    runs, start = [], 0
    for i in range(1, len(days) + 1):
        if i == len(days) or (days[i] - days[i - 1]).days > gap + 1:
            runs.append(days[start:i]); start = i
    hit = [r for r in runs if r[0] <= mid <= r[-1]]
    return (hit[0][0], hit[0][-1], len(hit[0])) if hit else None


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("domain", help="a data/domain_<name> folder")
    p.add_argument("gauge", help="USGS site number")
    p.add_argument("--aprfc", nargs="*", default=[], help="APRFC breakup-database location ids")
    p.add_argument("--period", nargs=2, default=["2004-10-01", "2026-09-30"], metavar=("FIRST", "LAST"))
    p.add_argument("--gap", type=int, default=3, help="days without 'e' still counted inside one run")
    a = p.parse_args()

    out = os.path.join(a.domain, "observations", "breakup")
    os.makedirs(out, exist_ok=True)
    rdb = fetch(NWIS.format(site=a.gauge, first=a.period[0], last=a.period[1]),
                os.path.join(out, f"USGS_{a.gauge}_dv_qualifiers.rdb"))
    e = estimated_days(rdb)
    db = json.loads(fetch(APRFC, os.path.join(out, "aprfc_breakupData.json")))

    first = pd.Timestamp(a.period[0]).year + 1
    last = pd.Timestamp(a.period[1]).year
    rows = []
    for wy in range(first, last + 1):
        run = winter_run(e, wy, a.gap)
        row = {"water_year": wy,
               "usgs_ice_start": run[0].date() if run else None,
               "usgs_ice_end": run[1].date() if run else None,
               "n_e": run[2] if run else 0}
        for i in a.aprfc:
            rec = db[i]["data"].get(str(wy), {})
            row[f"aprfc_{i}"] = rec.get("breakup") or None
        rows.append(row)
    df = pd.DataFrame(rows)
    with open(os.path.join(out, "aprfc_locations.txt"), "w") as f:
        for i in a.aprfc:
            f.write(f"aprfc_{i}\t{db[i]['name']}\n")
    df.to_csv(os.path.join(out, "breakup_dates.csv"), index=False)
    print(df.to_string(index=False))
    print(f"wrote {out}/breakup_dates.csv, {dt.date.today()}")


if __name__ == "__main__":
    main()
