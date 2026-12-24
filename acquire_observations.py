#!/usr/bin/env python3
"""Fetch or rebuild a domain's observations over its forcing_period, from the `observations:` block of its domain YAML.

Every key is optional, so a basin without the data leaves it out (the mass balance is the USGS benchmark glaciers' only):

  station_weather     [{source: isd|nwis|snotel|ghcnd, station, name,         stations/<elevation>/LVL2/<name>_hourly_LVL2_<year>.csv, hourly weather
                        elevation?, first?, last?, folder?}]     for the forcing correction (acquire_station_weather.py); a folder
                                                                 under stations/ keeps a station out of the temperature correction
  streamflow          {source: usgs|wsc, gauge}                  calibration/<source>_<gauge>_daily_flow.nc
  stream_temperature  {site, aquarius?, instantaneous?}          calibration/USGS_<site>_daily_temperature.nc; aquarius
                                                                 is an hourly export under observations/ in place of USGS's daily means,
                                                                 instantaneous: true averages USGS's 15-minute values instead
  grace               true                                       calibration/<domain>_grace_tws.nc, the cell holding GRU 1
  wgms_amce         {release, region, outlines: [RGI ids]}     calibration/<domain>_wgms_amce.nc, the annual mass change of the WGMS annual mass-change estimates (Dussaillant et al., 2025)
                                                                 from the unzipped WGMS release (a by-hand download), mean of the glaciers by area
  mass_balance        {release, balance: seasonal|annual}        calibration/<domain>_mass_balance_<balance>.nc from the
                                                                 USGS release table under observations/ (a by-hand download)
  velocity            true                                       storage/velocity/itslive_annual.npz
  lake_area           [{name, box: [W, S, E, N], usgs_site?}]    lake_area/<name>_{landsat,sentinel2}.csv, one scan a year

Paths are relative to the domain's observations folder; the clock is UTC, as the forcing is.

    ./acquire_observations.py domains/wolverine.yaml --only streamflow lake_area --jobs 8
"""

import argparse
import calendar
import csv
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from domain_config import load_config

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = ("station_weather", "streamflow","stream_temperature", "grace", "wgms_amce", "mass_balance", "velocity", "lake_area")


DRY = False
REDO = False


def run(*args):
    print("$ " + " ".join(str(x) for x in args), flush=True)
    if not DRY:
        subprocess.run([str(x) for x in args], check=True)


def period(c):
    first, last = c["forcing_period"]["first"], c["forcing_period"]["last"]
    y, m = (int(v) for v in last.split("-"))
    return f"{first}-01", f"{last}-{calendar.monthrange(y, m)[1]:02d}"


def lake_area(c, spec, obs, jobs):
    """One scan per sensor and year in parallel, merged by date and scene into one CSV per sensor."""
    start, end = period(c)
    first, last = int(start[:4]), int(end[:4])
    os.makedirs(os.path.join(obs, "lake_area"), exist_ok=True)
    for source, label, years in (("landsat", "landsat", range(first, last + 1)),
                                 ("sentinel2", "sentinel2", range(max(first, 2015), last + 1))):
        out = os.path.join(obs, "lake_area", f"{spec['name']}_{label}.csv")
        if os.path.exists(out) and not REDO:
            print(f"{out} exists, skipped (--redo scans it again)")
            continue
        parts = {}
        for y in years:
            parts[y] = os.path.join(obs, "lake_area", f".{spec['name']}_{label}_{y}.csv")
        def scan(y):
            if os.path.exists(parts[y] + ".done"):  # finished in an earlier, stopped run
                return
            lo, hi = max(f"{y}-01-01", start), min(f"{y}-12-31", end)
            args = [sys.executable, os.path.join(HERE, "acquire_lake_area.py"), *map(str, spec["box"]), lo, hi, parts[y], "--source", source]
            if spec.get("usgs_site"):
                args += ["--usgs-site", str(spec["usgs_site"])]
            run(*args)
            if not DRY:
                open(parts[y] + ".done", "w").close()
        with ThreadPoolExecutor(jobs) as pool:
            list(pool.map(scan, years))
        if DRY:
            continue
        rows = {}
        for y, f in parts.items():
            with open(f) as fh:
                for r in csv.DictReader(fh):
                    rows[(r["date"], r["scene"])] = r
            os.remove(f)
            os.remove(f + ".done")
        with open(out, "w", newline="") as fh:
            w = csv.DictWriter(fh, ["date", "scene", "water_km2", "bad", "snow", "q_cms"])
            w.writeheader()
            w.writerows(rows[k] for k in sorted(rows))
        print(f"{out}: {len(rows)} scenes")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("config", help="domain YAML in domains/")
    p.add_argument("--only", nargs="+", choices=KINDS, help="kinds to fetch; default every kind the YAML names")
    p.add_argument("--lakes", nargs="+", help="lake_area entries to scan, by name; default all")
    p.add_argument("--jobs", type=int, default=6, help="lake-area scans at once")
    p.add_argument("--redo", action="store_true", help="scan lake areas again where their CSV exists")
    p.add_argument("--dry-run", action="store_true", help="print the commands without running them")
    a = p.parse_args()
    global DRY, REDO
    DRY, REDO = a.dry_run, a.redo
    c = load_config(a.config)
    spec = c.get("observations") or {}
    obs = os.path.join(c["project_dir"], "observations")
    cal = os.path.join(obs, "calibration")
    os.makedirs(cal, exist_ok=True)
    start, end = period(c)
    py = sys.executable
    for kind in (a.only or [k for k in KINDS if k in spec]):
        if kind not in spec:
            print(f"{kind}: not in the YAML, skipped")
            continue
        s = spec[kind]
        if kind == "station_weather":
            for st in s:
                run(py, os.path.join(HERE, "acquire_station_weather.py"), st["source"], st["station"], st["name"],
                    st.get("first", start[:7]), st.get("last", end[:7]), os.path.join(obs, "stations", st.get("folder", "")),
                    *(["--elevation", st["elevation"]] if "elevation" in st else []))
        elif kind == "streamflow":
            run(py, os.path.join(HERE, "acquire_streamflow.py"), s["source"], s["gauge"], start, end,
                os.path.join(cal, f"{s['source'].upper()}_{s['gauge']}_daily_flow.nc"), "--model-utc-offset", 0)
        elif kind == "stream_temperature":
            args = [py, os.path.join(HERE, "acquire_stream_temperature.py"), s["site"], start, end,
                    os.path.join(cal, f"USGS_{s['site']}_daily_temperature.nc"), "--model-utc-offset", 0]
            if s.get("aquarius"):
                args += ["--aquarius", os.path.join(obs, s["aquarius"])]
            elif s.get("instantaneous"):
                args += ["--instantaneous"]
            run(*args)
        elif kind == "grace":
            run(py, os.path.join(HERE, "acquire_grace_tws.py"), "--attributes",
                os.path.join(c["project_dir"], "settings", "SUMMA", "attributes.nc"), "--gru", 1,
                os.path.join(cal, f"{c['domain'].lower()}_grace_tws.nc"))
        elif kind == "wgms_amce":
            run(py, os.path.join(HERE, "acquire_wgms_amce.py"), os.path.join(HERE, s["release"]), s["region"], ",".join(s["outlines"]),
                os.path.join(cal, f"{c['domain'].lower()}_wgms_amce.nc"), "--first", start[:4])
        elif kind == "mass_balance":
            run(py, os.path.join(HERE, "acquire_glacier_mass_balance.py"), os.path.join(obs, s["release"]), s["balance"],
                os.path.join(cal, f"{c['domain'].lower()}_mass_balance_{s['balance']}.nc"))
        elif kind == "velocity":
            run(py, os.path.join(HERE, "acquire_velocity.py"), a.config, "--first", start[:4])
        elif kind == "lake_area":
            for lake in s:
                if a.lakes and lake["name"] not in a.lakes:
                    continue
                lake_area(c, lake, obs, a.jobs)


if __name__ == "__main__":
    main()
