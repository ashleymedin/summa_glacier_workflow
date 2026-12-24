#!/usr/bin/env python3
"""Correct SUMMA forcing toward on-site weather stations and, optionally, glacier stake winter balances.

Reads the USGS Benchmark Glacier station records (<stations>/<elevation>/LVL2/*_15min_LVL2_*.csv, as
distributed with the glacier mass-balance data) and the monthly SUMMA forcing files, and writes corrected
copies of the forcing.  Longwave is copied unchanged.

  airtemp   K added, per HRU, calendar month and forcing hour type (wet or dry, by the forcing's own
            precipitation against --wet-threshold): the mean station-minus-forcing difference, with the
            station moved to each HRU's elevation by that month's lapse rate between the two stations, or with
            --temp-station by the forcing's own hourly difference between the HRU and that station's elevation
  spechum   multiplied, per HRU, calendar month and hour type: the ratio of mean station to mean forcing
            specific humidity, the station's from its relative humidity at the HRU's temperature (above) and
            pressure (below, or the forcing's without a barometer).
            Where the station has no humidity, --spechum-ratios supplies them (spechum_ratio_from_campaign.py)
            Without either (a SNOTEL has only temperature), the ratio that keeps the forcing's relative humidity at the
            corrected temperature
  SWRadAtm  multiplied, per HRU: the ratio of summed station to summed forcing incoming shortwave
  airpres   multiplied, per HRU: the ratio of mean station pressure, carried hypsometrically to the HRU
            elevation, to mean forcing pressure
  windspd   multiplied, every HRU alike, per calendar month: the ratio of mean station wind (--wind-station, or the
            longest wind record) to mean forcing wind at the station's elevation, times --wind-exposure (default 1, the station's wind, which SUMMA's
            windExposure then scales to the surface)
  pptrate   only with --stakes: the snowfall part multiplied, per HRU, by measured winter balance over the
            corrected forcing's snowfall at the stakes within --stake-window of the HRU (or the nearest such
            group), over each stake's fall-to-spring interval; rain is unchanged, and so is snowfall outside
            those intervals, the multiplier weighted by the share of stake intervals covering the month's
            15th.  With --precip-grad, the ratios are fitted jointly with SUMMA's precipElevGrad (precipitation
            x (1 + grad (z - z_hru)) within an HRU), each stake on the HRU of its nearest glacier domain
            (--glacier-state) and its snowfall the HRU's own, lapsed as SUMMA does.  Snowfall is split on wet-bulb temperature as SUMMA does, with --temp-crit-rain and
            --temp-range.  Only stakes above --stake-min-elev count: the terminus
            stakes below it stay warm into autumn (0.2-1.0 m w.e. of winter ablation), so winter rain and melt there
            take snowfall the winter balance never sees.
            With --gauge-shield, every HRU the stakes leave out instead takes the ratio
            of the station's weighing-gauge catch, corrected for wind undercatch, to the forcing's
            precipitation at the gauge's elevation, summed over the full hours the gauge, wind and
            temperature all record.  The catch efficiency is Eq. 3 of Kochendorfer et al. (2017, HESS 21,
            3525) for gauge-height wind (capped at 7.2 m s-1) and air temperature; without --gauge-shield
            those HRUs keep their precipitation.  The gauge ratio scales rain and snow alike, in every month.
            With --gauge-rain as well, the precipitation the stakes leave (rain, and snowfall outside the
            stake intervals) and all of an HRU without stakes are instead multiplied per calendar month by
            each gauge's corrected catch over the forcing's precipitation at its elevation, interpolated in
            elevation between the gauges and held at the end gauges beyond them.
            With --glacier-snow-factor the stake ratios leave the forcing: the staked HRUs keep the forcing's
            precipitation, or with --gauge-rain the gauges' monthly scaling, and each one's ratio over that mean multiplier on the
            stake-interval snowfall is written to corrections.csv as frozenPrecipMultip_glacier, SUMMA's snowfall
            multiplier on the glacier domains only, since the stakes include snow blown and avalanched onto the ice.
            With --rain-grad as well (needs --precip-grad and --gauge-rain), the rain of an HRU above the highest gauge is
            multiplied by 1 + gamma (z_hru - z_gauge), the stakes' precipitation gradient carried up from that gauge, the
            rain split from the snow on wet-bulb temperature as above.
            With --gauge-rain-only as well, the gauges and the gradient scale the rain alone: snowfall keeps the forcing's amount,
            and the glacier snowfall ratios stay the stakes' over it.

--correct names the variables to correct (default all); the rest are copied unchanged and the precipitation phase sees
them unchanged. A station folder holds 15-minute files, or hourly ones (*_hourly_LVL2_*.csv, read only where it has no
15-minute files), from acquire_station_weather.py for stations outside the USGS records, or only daily mean temperatures
(*_daily_LVL2_*.csv), given the forcing's own daily cycle at the station's elevation. --wind-10m lists the stations
whose wind is at 10 m (an airport's), carried to a 2 m gauge orifice by a log profile for the catch efficiency.

A correction is applied only where the data exist; the others stay at 0 or 1.  Station values are hourly
means of the 15-minute samples in the hour ending at each forcing time, precipitation the sum of all four.  The corrections are written to
corrections.csv beside the corrected files.

With --fit-years FIRST LAST every offset, ratio and gradient is fitted on those water years' station and stake data only and
applied to all the forcing, so the other years test the fit.

    ./correct_forcing_to_station.py $S/domain_Wolverine/forcing/SUMMA_input $S/domain_Wolverine/observations/stations \\
        $S/domain_Wolverine/settings/SUMMA/attributes.nc $S/domain_Wolverine/forcing/SUMMA_input/station_corrected \\
        --stakes $S/domain_Wolverine/observations/storage/mass_balance/Input_Wolverine_Glaciological_Data.csv
"""

import argparse
import csv
import glob
import os
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import numpy as np
from netCDF4 import Dataset

EPOCH = datetime(1900, 1, 1, tzinfo=timezone.utc)   # forcing time is hours since 1900-01-01 UTC
LOCAL = ZoneInfo("America/Anchorage")
G, R_DRY = 9.80665, 287.05                           # m s-2, J kg-1 K-1
DEFAULT_LAPSE = -0.0065                              # K m-1
STANDARD_UTC = 9                                     # h, UTC minus Alaska standard time, the day of a daily record
FIT_HOURS = None                                     # (first, last) forcing hours the corrections are fitted on, from --fit-years
SUMMER_END = {}                                      # year: date of the glacier-wide balance minimum, from --stake-summer-end
COLUMNS = {"site_temp": "T", "site_temp_USGS": "T", "RelHum": "RH", "Barom": "P", "ShortwaveIn": "SW", "WindSpeed": "U",
           "Precip_Weighing_Incremental": "PR", "Precip_Incremental": "PR"}
WIND_10M_TO_GAUGE = np.log(2.0 / 0.01) / np.log(10.0 / 0.01)  # log profile, z0 0.01 m: 10 m wind to a 2 m gauge orifice
CATCH = {"SA": (0.0348, 1.366, 0.779), "UN": (0.0785, 0.729, 0.407)}   # Kochendorfer et al. (2017) Table 2, gauge height
U_CATCH_MAX = 7.2                                                      # m s-1, where those fits end
VARIABLES = ("airtemp", "spechum", "SWRadAtm", "airpres", "windspd", "pptrate")


def parse_time(text):
    """A station time stamp, either YYYY/MM/DD HH:MM or M/D/YYYY H:MM."""
    for fmt in ("%Y/%m/%d %H:%M", "%m/%d/%Y %H:%M"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            pass
    raise ValueError(f"unrecognised station time {text!r}")


def read_station(folder):
    """Hourly means {variable: {hour: value}} of one station's 15-minute records, or of its hourly ones where it has
    none; T degC, RH %, P kPa, SW W m-2, U m s-1; PR is the hour's total in mm, kept only where all its samples exist."""
    sums, counts, need = {}, {}, {}
    files = [(f, 4) for f in sorted(glob.glob(os.path.join(folder, "LVL2", "*_15min_LVL2_*.csv")))]
    files = files or [(f, 1) for f in sorted(glob.glob(os.path.join(folder, "LVL2", "*_hourly_LVL2_*.csv")))]
    for f, per_hour in files:
        with open(f) as fh:
            rows = csv.reader(fh)
            head = next(rows)
            utc = head.index("UTC_time") if "UTC_time" in head else None
            loc = None if utc is not None else head.index("local_time")
            cols = {COLUMNS[c]: head.index(c) for c in COLUMNS if c in head}
            last = None
            for r in rows:
                if utc is not None:
                    t = parse_time(r[utc]).replace(tzinfo=timezone.utc)
                else:
                    # local-time-only records: the repeated hour at the end of daylight time takes the later fold
                    naive = parse_time(r[loc])
                    t = naive.replace(tzinfo=LOCAL, fold=0).astimezone(timezone.utc)
                    if last is not None and t <= last:
                        t = naive.replace(tzinfo=LOCAL, fold=1).astimezone(timezone.utc)
                    last = t
                    t = t + timedelta(minutes=60 // per_hour)  # these stamp the start of the sample, the others its end
                hour = int(np.ceil((t - EPOCH).total_seconds() / 3600.0))
                need[hour] = per_hour
                for v, i in cols.items():
                    try:
                        x = float(r[i])
                    except (ValueError, IndexError):
                        continue
                    if not np.isfinite(x):
                        continue
                    sums.setdefault(v, {})
                    counts.setdefault(v, {})
                    sums[v][hour] = sums[v].get(hour, 0.0) + x
                    counts[v][hour] = counts[v].get(hour, 0) + 1
    out = {v: {h: s / counts[v][h] for h, s in d.items()} for v, d in sums.items() if v != "PR"}
    if not files:
        out.update(read_daily(folder))
    if "PR" in sums:
        out["PR"] = {h: s for h, s in sums["PR"].items() if counts["PR"][h] == need[h]}
    return out


def read_daily(folder):
    """One station's daily mean temperatures on every hour of their standard-time day, {"T": {hour: degC}, "daily": True}."""
    series = {}
    for f in sorted(glob.glob(os.path.join(folder, "LVL2", "*_daily_LVL2_*.csv"))):
        with open(f) as fh:
            for r in csv.DictReader(fh):
                start = datetime.strptime(r["local_date"], "%Y/%m/%d").replace(tzinfo=timezone.utc) + timedelta(hours=STANDARD_UTC)
                h0 = int((start - EPOCH).total_seconds() // 3600)
                series.update({h: float(r["site_temp"]) for h in range(h0, h0 + 24)})
    return {"T": series, "daily": True} if series else {}


def add_daily_cycle(series, hours, t):
    """A daily station's {hour: degC} with the departure of t (K, at its elevation, on hours) from its own mean of the day."""
    _, day = np.unique((hours - STANDARD_UTC) // 24, return_inverse=True)
    cycle = t - (np.bincount(day, t) / np.bincount(day))[day]
    return {h: series[h] + c for h, c in zip(hours.tolist(), cycle) if h in series}


def catch_efficiency(u, t_c, shield):
    """Gauge catch efficiency (-) from gauge-height wind (m s-1) and air temperature (degC), Kochendorfer et al. (2017) Eq. 3."""
    a, b, c = CATCH[shield]
    return np.exp(-a * np.minimum(u, U_CATCH_MAX) * (1.0 - np.arctan(b * t_c) + c))


def specific_humidity(rh, t_c, p_kpa):
    """Specific humidity (kg kg-1) from relative humidity (%), temperature (degC) and pressure (kPa), Bolton (1980)."""
    e = rh / 100.0 * 0.6112 * np.exp(17.67 * t_c / (t_c + 243.5))
    return 0.622 * e / (p_kpa - 0.378 * e)


def wet_bulb(t_k, q, p_pa):
    """Wet-bulb temperature (K) from air temperature (K), specific humidity and pressure (Pa), Stull (2011)."""
    t = t_k - 273.15
    e = q * p_pa / (0.622 + 0.378 * q)
    rh = np.clip(100.0 * e / (611.2 * np.exp(17.67 * t / (t + 243.5))), 1.0, 100.0)
    return (t * np.arctan(0.151977 * np.sqrt(rh + 8.313659)) + np.arctan(t + rh) - np.arctan(rh - 1.676331)
            + 0.00391838 * rh ** 1.5 * np.arctan(0.023101 * rh) - 4.686035 + 273.15)


def snow_fraction(t_k, q, p_pa, crit, width):
    """Frozen share of precipitation (-), linear in wet-bulb temperature over width (K) centred on crit (K), as SUMMA."""
    return np.clip((crit + width / 2.0 - wet_bulb(t_k, q, p_pa)) / width, 0.0, 1.0)


def along_elevation(z_hru, values, z):
    """values (time, hru) interpolated linearly in elevation to z, extrapolated from the end pair."""
    k = np.argsort(z_hru)
    zs, v = z_hru[k], values[:, k]
    i = int(np.clip(np.searchsorted(zs, z) - 1, 0, len(zs) - 2))
    w = (z - zs[i]) / (zs[i + 1] - zs[i])
    return v[:, i] + (v[:, i + 1] - v[:, i]) * w


def stake_start(visit, year):
    """First day of the stake snowfall: the glacier-wide balance minimum (SUMMER_END), else the fall visit, else 30 Sep."""
    if year in SUMMER_END:
        return SUMMER_END[year]
    return datetime.strptime(visit, "%Y/%m/%d") if visit != "nan" else datetime(year, 9, 30)


def stake_ratios(path, hours, z, snow, min_elev, window):
    """Per HRU, summed stake winter balance over summed forcing snowfall (both mm) at the stakes near it, and
    per calendar month (index 1-12) the share of the stakes' fall-to-spring intervals that cover its 15th."""
    rows = list(csv.DictReader(open(path)))
    fall = {(int(r["Year"]), r["site_name"]): r["fall_date"] for r in rows}
    stakes, spans = [], []
    for r in rows:
        if r["bw"] in ("nan", "") or float(r["elevation"]) < min_elev:
            continue
        y = int(r["Year"])
        start = stake_start(fall.get((y - 1, r["site_name"]), "nan"), y - 1)
        end = datetime.strptime(r["spring_date"], "%Y/%m/%d")
        h0 = (start.replace(tzinfo=timezone.utc) - EPOCH).total_seconds() / 3600.0
        h1 = (end.replace(tzinfo=timezone.utc) - EPOCH).total_seconds() / 3600.0
        sel = (hours > h0) & (hours <= h1)
        if sel.sum() < 0.9 * (h1 - h0) or (FIT_HOURS and not FIT_HOURS[0] < h1 <= FIT_HOURS[1]):
            continue
        ze = float(r["elevation"])
        stakes.append((ze, 1000.0 * float(r["bw"]), along_elevation(z, snow[sel], ze).sum()))
        spans.append((start, end))
    ratio, used, cover = np.ones(len(z)), [[] for _ in z], np.zeros(13)
    if not stakes:
        return ratio, used, cover
    for m in range(1, 13):
        cover[m] = np.mean([any(s <= datetime(y, m, 15) <= e for y in (s.year, e.year)) for s, e in spans])
    ze = np.array([s[0] for s in stakes])
    for j, zj in enumerate(z):
        if zj < min_elev:
            continue
        near = np.abs(ze - zj) <= window
        if not near.any():
            near = np.abs(ze - ze[np.argmin(np.abs(ze - zj))]) <= window
        used[j] = [s for s, n in zip(stakes, near) if n]
        ratio[j] = sum(s[1] for s in used[j]) / sum(s[2] for s in used[j])
    return ratio, used, cover


def stake_ratios_graded(path, hours, z, snow_at, min_elev, dom_elev=None):
    """Per HRU, summed stake winter balance over the HRU's own forcing snowfall at each stake's elevation, scaled by
    (1 + gamma (z_stake - z_hru)) as SUMMA's precipElevGrad does, with gamma (m-1) the least-squares fit over every
    stake-year; each stake belongs to the HRU of the glacier domain nearest its elevation (dom_elev, a list of
    (hru index, elevation)), or to the HRU nearest its elevation without them.  snow_at(sel, j, z) is the HRU's snowfall (mm)
    on the selected hours at elevation z.  Returns the ratios, the stake-years used, the monthly cover and gamma."""
    rows = list(csv.DictReader(open(path)))
    fall = {(int(r["Year"]), r["site_name"]): r["fall_date"] for r in rows}
    stakes, spans = [], []
    for r in rows:
        if r["bw"] in ("nan", "") or float(r["elevation"]) < min_elev:
            continue
        y = int(r["Year"])
        start = stake_start(fall.get((y - 1, r["site_name"]), "nan"), y - 1)
        end = datetime.strptime(r["spring_date"], "%Y/%m/%d")
        h0 = (start.replace(tzinfo=timezone.utc) - EPOCH).total_seconds() / 3600.0
        h1 = (end.replace(tzinfo=timezone.utc) - EPOCH).total_seconds() / 3600.0
        sel = (hours > h0) & (hours <= h1)
        if sel.sum() < 0.9 * (h1 - h0) or (FIT_HOURS and not FIT_HOURS[0] < h1 <= FIT_HOURS[1]):
            continue
        ze = float(r["elevation"])
        j = min(dom_elev, key=lambda d: abs(d[1] - ze))[0] if dom_elev else int(np.argmin(np.abs(z - ze)))
        stakes.append((ze, 1000.0 * float(r["bw"]), snow_at(sel, j, ze), j))
        spans.append((start, end))
    ratio, used, cover = np.ones(len(z)), [[] for _ in z], np.zeros(13)
    if not stakes:
        return ratio, used, cover, 0.0
    for m in range(1, 13):
        cover[m] = np.mean([any(s <= datetime(y, m, 15) <= e for y in (s.year, e.year)) for s, e in spans])
    bw = np.array([s[1] for s in stakes]); f = np.array([s[2] for s in stakes]); hj = np.array([s[3] for s in stakes])
    dz = np.array([s[0] for s in stakes]) - z[hj]

    def fit(g):
        r = np.ones(len(z))
        for j in set(hj):
            k = hj == j
            r[j] = bw[k].sum() / ((1.0 + g * dz[k]) * f[k]).sum()
        return r, np.sum((bw - r[hj] * (1.0 + g * dz) * f) ** 2)

    grid = np.arange(0.0, 0.00501, 0.00005)
    gamma = grid[int(np.argmin([fit(g)[1] for g in grid]))]
    r, _ = fit(gamma)
    for j in set(hj):
        ratio[j] = r[j]
        used[j] = [s for s in stakes if s[3] == j]
    return ratio, used, cover, gamma


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("forcing", help="directory of the monthly SUMMA forcing files")
    p.add_argument("stations", help="station directory (observations/stations), one subdirectory per station elevation (m)")
    p.add_argument("attributes", help="SUMMA attributes file, for the HRU elevations")
    p.add_argument("output", help="directory to write the corrected forcing to")
    p.add_argument("--stakes", help="Input_<glacier>_Glaciological_Data.csv; scale precipitation to the winter balances")
    p.add_argument("--stake-summer-end", help="Output_<glacier>_Glacier_Wide_solutions_calibrated.csv; stake snowfall counts from its Ba_Date, not the fall visit")
    p.add_argument("--stake-min-elev", type=float, default=800.0,
                   help="lowest stake used, m: below the gap between Wolverine's terminus stakes (440-650 m) and the next up (990 m)")
    p.add_argument("--stake-window", type=float, default=200.0, help="stakes within this of an HRU's elevation, m")
    p.add_argument("--glacier-state", help="cold state with DOMelev; stakes then belong to the nearest glacier domain's HRU")
    p.add_argument("--stake-gru", type=int, help="GRU whose glaciers hold the stakes, in a domain of several (with --glacier-state)")
    p.add_argument("--precip-grad", action="store_true",
                   help="fit SUMMA's precipElevGrad to the stakes with the stake ratios, each stake on its nearest HRU")
    p.add_argument("--temp-crit-rain", type=float, default=273.16, help="wet-bulb rain/snow threshold, K")
    p.add_argument("--temp-range", type=float, default=2.0, help="wet-bulb range over which the phase changes, K")
    p.add_argument("--wet-threshold", type=float, default=0.1,
                   help="forcing precipitation above which an hour is corrected as wet, mm/h")
    p.add_argument("--wind-exposure", type=float, default=1.0,
                   help="off-ice surface wind as a fraction of the station's; 0 leaves the wind unchanged")
    p.add_argument("--gauge-shield", choices=sorted(CATCH),
                   help="wind shield of the station's weighing gauge (SA single-Alter, UN none); scales the "
                        "precipitation of HRUs without stakes to the undercatch-corrected gauge")
    p.add_argument("--gauge-rain", action="store_true",
                   help="scale the precipitation the stakes leave by every gauge's monthly catch (needs --gauge-shield)")
    p.add_argument("--glacier-snow-factor", action="store_true",
                   help="write the stake ratios as SUMMA's glacier-domain frozenPrecipMultip instead of applying them to the forcing")
    p.add_argument("--rain-grad", nargs="?", type=float, const="stakes", metavar="GRAD",
                   help="rain above the highest gauge rises with the stakes' gradient, or with GRAD (m-1) where given "
                        "(needs --precip-grad and --gauge-rain)")
    p.add_argument("--gauge-rain-only", action="store_true",
                   help="the gauges scale rain alone, snowfall keeps the forcing's amount (needs --gauge-rain and --glacier-snow-factor)")
    p.add_argument("--spechum-ratios", help="CSV of hruId, month, ratio for the months the station has no humidity for")
    p.add_argument("--correct", nargs="+", choices=VARIABLES, default=list(VARIABLES),
                   help="the variables to correct, default all; the others are copied unchanged")
    p.add_argument("--wind-10m", type=int, nargs="+", default=[], metavar="ELEV",
                   help="stations (folder elevation) whose wind is at 10 m, carried to the gauge's 2 m for the catch efficiency")
    p.add_argument("--wind-station", type=int, metavar="ELEV",
                   help="station (folder elevation) the wind is scaled to; default the one with the longest wind record")
    p.add_argument("--temp-station", type=int, metavar="ELEV",
                   help="station (folder elevation) the temperature comes from alone, carried to each HRU by the forcing's "
                        "own hourly difference in elevation; no second station or lapse rate needed")
    p.add_argument("--fit-years", type=int, nargs=2, metavar=("FIRST", "LAST"),
                   help="fit every correction on water years FIRST to LAST (1 Oct to 30 Sep) only; it is applied to all of the forcing")
    a = p.parse_args()
    global FIT_HOURS
    if a.stake_summer_end:
        SUMMER_END.update({int(r["Year"]): datetime.strptime(r["Ba_Date"], "%Y/%m/%d")
                           for r in csv.DictReader(open(a.stake_summer_end)) if r["Ba_Date"].lower() not in ("", "nan")})
    if a.fit_years:
        FIT_HOURS = tuple((datetime(y, 10, 1, tzinfo=timezone.utc) - EPOCH).total_seconds() / 3600.0 for y in (a.fit_years[0] - 1, a.fit_years[1]))

    with Dataset(a.attributes) as d:
        hru_elev = dict(zip(np.array(d["hruId"][:]).astype(int), np.array(d["elevation"][:], float)))
        gru_of = dict(zip(np.array(d["hruId"][:]).astype(int), np.array(d["hru2gruId"][:]).astype(int)))
    stations = {int(os.path.basename(s)): read_station(s)
                for s in sorted(glob.glob(os.path.join(a.stations, "*"))) if os.path.basename(s).isdigit()}
    if a.temp_station is None and len(stations) < 2:
        raise SystemExit("two stations are needed for the temperature lapse rate, or name one with --temp-station")
    main_z = a.temp_station if a.temp_station is not None else max(stations, key=lambda z: len(stations[z].get("T", {})))
    upper_z = None if a.temp_station is not None else [z for z in stations if z != main_z][0]
    st_main = stations[main_z]
    sw_z = max(stations, key=lambda z: len(stations[z].get("SW", {})))
    print(f"temperature from {main_z} m, " + (f"lapse rate against {upper_z} m" if upper_z else "the forcing's own lapse")
          + f"; shortwave from {sw_z} m "
          f"({len(stations[sw_z].get('SW', {}))} h)")

    # forcing, all files
    files = sorted(glob.glob(os.path.join(a.forcing, "*.nc")))
    hours, frc = [], {v: [] for v in ("airtemp", "spechum", "SWRadAtm", "airpres", "pptrate", "windspd")}
    for f in files:
        with Dataset(f) as d:
            if "time" not in d.variables or "airtemp" not in d.variables:
                continue
            hours.append(np.array(d["time"][:]).astype(int))
            hru_ids = np.array(d["hruId"][:]).astype(int)
            for v in frc:
                frc[v].append(np.array(d[v][:], float))
    hours = np.concatenate(hours)
    hru_gru = [gru_of[int(h)] for h in hru_ids]
    frc = {v: np.concatenate(x) for v, x in frc.items()}
    month = np.array([(EPOCH + timedelta(hours=int(h))).month for h in hours])
    in_fit = (hours >= FIT_HOURS[0]) & (hours < FIT_HOURS[1]) if FIT_HOURS else np.ones(len(hours), bool)
    z = np.array([hru_elev[h] for h in hru_ids])
    nh = len(hru_ids)
    for sz, st in stations.items():
        if st.get("daily"):
            st["T"] = add_daily_cycle(st["T"], hours, along_elevation(z, frc["airtemp"], sz))

    def on_hours(series):
        return np.where(in_fit, np.array([series.get(h, np.nan) for h in hours]), np.nan)

    # monthly lapse rate between the two stations
    t_main = on_hours(st_main.get("T", {}))
    lapse = np.full(13, DEFAULT_LAPSE)
    if upper_z is None:
        t_hru = t_main[:, None] + 273.15 + frc["airtemp"] - along_elevation(z, frc["airtemp"], main_z)[:, None]
    else:
        t_up = on_hours(stations[upper_z].get("T", {}))
        for m in range(1, 13):
            ok = (month == m) & np.isfinite(t_main) & np.isfinite(t_up)
            if ok.sum() > 24 * 30:
                lapse[m] = np.mean(t_up[ok] - t_main[ok]) / (upper_z - main_z)
        t_hru = t_main[:, None] + lapse[month][:, None] * (z[None, :] - main_z) + 273.15

    # hour type per HRU: 1 where the forcing precipitates, 0 where it is dry
    wet = (frc["pptrate"] * 3600.0 > a.wet_threshold).astype(int)

    def by_type(fit, valid, neutral):
        """fit(ok, j) over the valid hours per hour type, month and HRU, as (2, 13, nh).
        A type with under 5 days of hours takes the month's all-hour fit; a month under 30 days keeps neutral."""
        out = np.full((2, 13, nh), neutral)
        for j in range(nh):
            for m in range(1, 13):
                sel = (month == m) & valid(j)
                if sel.sum() <= 24 * 30:
                    continue
                out[:, m, j] = fit(sel, j)
                for k in (0, 1):
                    ok = sel & (wet[:, j] == k)
                    if ok.sum() > 24 * 5:
                        out[k, m, j] = fit(ok, j)
        return out

    # temperature: additive offset per hour type, month and HRU
    offset = by_type(lambda ok, j: np.mean(t_hru[ok, j] - frc["airtemp"][ok, j]),
                     lambda j: np.isfinite(t_hru[:, j]), 0.0)

    ratio = {v: np.ones(nh) for v in ("SWRadAtm", "airpres", "pptrate")}
    # wind: monthly ratio at the station with the most wind, the same for every HRU
    wind = np.ones(13)
    wz = a.wind_station if a.wind_station is not None else max(stations, key=lambda s: len(stations[s].get("U", {})))
    print(f"wind from {wz} m ({len(stations[wz].get('U', {}))} h)")
    if a.wind_exposure > 0:
        u_st = on_hours(stations[wz].get("U", {}))
        u_frc = along_elevation(z, frc["windspd"], wz)
        all_ok = np.isfinite(u_st)
        if all_ok.sum() > 24 * 365:
            wind[:] = a.wind_exposure * u_st[all_ok].mean() / u_frc[all_ok].mean()
            for m in range(1, 13):
                ok = all_ok & (month == m)
                if ok.sum() > 24 * 30:
                    wind[m] = a.wind_exposure * u_st[ok].mean() / u_frc[ok].mean()
    # shortwave: ratio of sums, no elevation adjustment
    sw = on_hours(stations[sw_z].get("SW", {}))
    sw = np.where(sw < 0, 0.0, sw)
    for j in range(nh):
        ok = np.isfinite(sw)
        if ok.sum() > 24 * 365:
            ratio["SWRadAtm"][j] = sw[ok].sum() / frc["SWRadAtm"][ok, j].sum()
    # station pressure carried to each HRU, the forcing's where the station has no barometer
    rh, pk = on_hours(st_main.get("RH", {})), on_hours(st_main.get("P", {}))
    p_hru = pk[:, None] * 1000.0 * (t_hru / (t_main[:, None] + 273.15)) ** (-G / (R_DRY * lapse[month][:, None]))
    p_hru = np.where(np.isfinite(p_hru), p_hru, frc["airpres"])
    # humidity (monthly): the station's relative humidity at each HRU's temperature and pressure
    q = specific_humidity(rh[:, None], t_hru - 273.15, p_hru / 1000.0)
    has_rh = np.isfinite(rh).sum() > 24 * 365  # a shorter humidity record is left to --spechum-ratios
    q_ratio = by_type(lambda ok, j: q[ok, j].mean() / frc["spechum"][ok, j].mean(), lambda j: has_rh & np.isfinite(q[:, j]), 1.0)
    if a.spechum_ratios:
        for r in csv.DictReader(open(a.spechum_ratios)):
            j, m = list(hru_ids).index(int(r["hruId"])), int(r["month"])
            if np.all(q_ratio[:, m, j] == 1.0):
                q_ratio[:, m, j] = float(r["ratio"])
    for j in range(nh):
        ok = np.isfinite(pk) & np.isfinite(t_hru[:, j])
        if ok.sum() > 24 * 365:
            ratio["airpres"][j] = p_hru[ok, j].mean() / frc["airpres"][ok, j].mean()

    # variables left out of --correct keep the forcing's values, here and in the precipitation phase below
    if "airtemp" not in a.correct:
        offset[:] = 0.0
    if "airtemp" not in a.correct or a.temp_station is not None:
        remap = os.path.join(a.forcing, "remap.csv")  # the forcing's own lapse, for the snowfall phase and SUMMA's tempLapseRate
        if os.path.exists(remap):
            row = next(r for r in csv.reader(open(remap)) if r and r[0] == "lapse_rate_K_per_km")
            lapse[1:] = np.array(row[1:13], float) / 1000.0
    if "spechum" not in a.correct:
        q_ratio[:] = 1.0
    if "airtemp" in a.correct and not has_rh and not a.spechum_ratios:  # a temperature-only station: the forcing's relative humidity is kept
        es = lambda t: np.exp(17.67 * (t - 273.15) / (t - 29.65))
        t_new = frc["airtemp"] + offset[wet, month[:, None], np.arange(nh)[None, :]]
        q_same_rh = frc["spechum"] * es(t_new) / es(frc["airtemp"])
        q_ratio = by_type(lambda ok, j: q_same_rh[ok, j].mean() / frc["spechum"][ok, j].mean(), lambda j: np.ones(len(hours), bool), 1.0)
    for v in ("SWRadAtm", "airpres"):
        if v not in a.correct:
            ratio[v][:] = 1.0
    if "windspd" not in a.correct:
        wind[:] = 1.0

    # precipitation: stake winter balance against the corrected forcing's snowfall
    used, cover, gamma = [[] for _ in z], np.zeros(13), 0.0
    if a.stakes:
        cols = np.arange(nh)[None, :]
        snow_frac = snow_fraction(frc["airtemp"] + offset[wet, month[:, None], cols],
                                  frc["spechum"] * q_ratio[wet, month[:, None], cols],
                                  frc["airpres"] * ratio["airpres"][None, :], a.temp_crit_rain, a.temp_range)
        snow = np.maximum(frc["pptrate"], 0.0) * 3600.0 * snow_frac
        if a.precip_grad:
            def snow_at(sel, j, ze):
                t = frc["airtemp"][sel, j] + offset[wet[sel, j], month[sel], j] + lapse[1:].mean() * (ze - z[j])  # SUMMA's tempLapseRate, build_cases.py
                fr = snow_fraction(t, frc["spechum"][sel, j] * q_ratio[wet[sel, j], month[sel], j],
                                   frc["airpres"][sel, j] * ratio["airpres"][j], a.temp_crit_rain, a.temp_range)
                return (np.maximum(frc["pptrate"][sel, j], 0.0) * 3600.0 * fr).sum()
            dom_elev = None
            if a.glacier_state:
                with Dataset(a.glacier_state) as d:
                    ze, typ = np.array(d["DOMelev"][0], float), np.array(d["domType"][0])
                    ids = np.array(d["hruId"][:]).astype(int)
                dom_elev = [(list(hru_ids).index(ids[h]), ze[h, k]) for h, k in zip(*np.nonzero(np.isin(typ, (2, 3))))]
                if a.stake_gru:  # the stakes are on this GRU's glaciers
                    dom_elev = [(j, e) for j, e in dom_elev if hru_gru[j] == a.stake_gru]
                print("glacier domains (HRU index, elevation):", [(j, round(e)) for j, e in dom_elev])
            ratio["pptrate"], used, cover, gamma = stake_ratios_graded(a.stakes, hours, z, snow_at, a.stake_min_elev, dom_elev)
        else:
            ratio["pptrate"], used, cover = stake_ratios(a.stakes, hours, z, snow, a.stake_min_elev, a.stake_window)
    staked = np.array([bool(u) for u in used])

    # precipitation: undercatch-corrected gauge for the HRUs the stakes leave out
    gauge = ""
    if a.gauge_shield:
        gz = max(stations, key=lambda s: len(stations[s].get("PR", {})))
        pr, u, tg = (on_hours(stations[gz].get(v, {})) for v in ("PR", "U", "T"))
        u = u * (WIND_10M_TO_GAUGE if gz in a.wind_10m else 1.0)
        ok = np.isfinite(pr) & np.isfinite(u) & np.isfinite(tg)
        if ok.sum() > 24 * 365:
            caught = pr[ok] / catch_efficiency(u[ok], tg[ok], a.gauge_shield)
            forced = along_elevation(z, np.maximum(frc["pptrate"][ok], 0.0) * 3600.0, gz)
            gauge = f"{gz} m gauge, {ok.sum()} h, catch {pr[ok].sum() / caught.sum():.2f}"
            for j in range(nh):
                if not used[j]:
                    ratio["pptrate"][j] = caught.sum() / forced.sum()

    # precipitation the stakes leave: each gauge's monthly corrected catch, interpolated in elevation
    gauge_month = np.ones((13, nh))
    gauge_sites = []
    if a.gauge_rain:
        if not a.gauge_shield:
            raise SystemExit("--gauge-rain needs --gauge-shield for the undercatch correction")
        forced_all = np.maximum(frc["pptrate"], 0.0) * 3600.0
        zs, rs = [], []
        for gz in sorted(stations):
            pr, u, tg = (on_hours(stations[gz].get(v, {})) for v in ("PR", "U", "T"))
            u = u * (WIND_10M_TO_GAUGE if gz in a.wind_10m else 1.0)
            ok = np.isfinite(pr) & np.isfinite(u) & np.isfinite(tg)
            if ok.sum() <= 24 * 365:
                continue
            caught = np.where(ok, pr / catch_efficiency(np.where(ok, u, 0.0), np.where(ok, tg, 0.0), a.gauge_shield), 0.0)
            forced = along_elevation(z, forced_all, gz)
            r = np.ones(13)
            for m in range(1, 13):
                sel = ok & (month == m)
                if sel.sum() > 24 * 30:
                    r[m] = caught[sel].sum() / forced[sel].sum()
            zs.append(gz)
            rs.append(r)
            gauge_sites.append((gz, ok.sum(), r))
        if not zs:
            raise SystemExit("--gauge-rain: no gauge has a year of precipitation, wind and temperature")
        for m in range(1, 13):
            gauge_month[m] = np.interp(z, zs, [r[m] for r in rs])

    # the stake ratio over the multiplier the staked HRUs keep, weighted by the stake-interval snowfall
    glacier_factor = np.ones(nh)
    if a.glacier_snow_factor and staked.any():
        weight = snow * cover[month][:, None]
        kept = gauge_month[month[:, None], np.arange(nh)[None, :]] if a.gauge_rain and not a.gauge_rain_only else np.ones_like(snow)
        for j in np.nonzero(staked)[0]:
            glacier_factor[j] = ratio["pptrate"][j] * weight[:, j].sum() / (kept[:, j] * weight[:, j]).sum()
        if a.stake_gru:  # the other GRUs' glaciers get the snowfall of the staked HRU nearest in elevation, up the stakes' gradient
            amount = (kept * weight).sum(axis=0)
            for j in range(nh):
                if hru_gru[j] != a.stake_gru and z[j] > a.stake_min_elev - 200.0:
                    n = min(np.nonzero(staked)[0], key=lambda q: abs(z[q] - z[j]))
                    glacier_factor[j] = glacier_factor[n] * amount[n] / amount[j] * (1.0 + gamma * (z[j] - z[n]))

    if a.gauge_rain_only and not (a.gauge_rain and a.glacier_snow_factor):
        raise SystemExit("--gauge-rain-only needs --gauge-rain and --glacier-snow-factor")

    # rain above the highest gauge: the stakes' gradient carried up from it
    rain_grad = np.ones(nh)
    if a.rain_grad:
        if not (a.precip_grad and a.gauge_rain and a.glacier_snow_factor):
            raise SystemExit("--rain-grad needs --precip-grad, --gauge-rain and --glacier-snow-factor")
        z_top = max(g[0] for g in gauge_sites)
        g_rain = gamma if a.rain_grad == "stakes" else a.rain_grad
        rain_grad = 1.0 + g_rain * np.maximum(0.0, np.asarray(z, float) - z_top)

    # write the corrected files
    os.makedirs(a.output, exist_ok=True)
    for f in files:
        with Dataset(f) as s, Dataset(os.path.join(a.output, os.path.basename(f)), "w", format="NETCDF4") as d:
            d.setncatts({k: s.getncattr(k) for k in s.ncattrs()})
            d.history = "corrected toward on-site weather stations by correct_forcing_to_station.py"
            for name, dim in s.dimensions.items():
                d.createDimension(name, None if dim.isunlimited() else len(dim))
            m_file = np.array([(EPOCH + timedelta(hours=int(h))).month for h in np.array(s["time"][:])])[:, None]
            wet_file = (np.array(s["pptrate"][:], float) * 3600.0 > a.wet_threshold).astype(int)
            cols = np.arange(nh)[None, :]
            # precipitation multiplier: the stake ratio on the snowfall inside the stake intervals, else the gauge's
            p_mult = np.broadcast_to(ratio["pptrate"][None, :], wet_file.shape)
            g_mult = gauge_month[m_file, cols]
            if a.gauge_rain:
                p_mult = np.where(staked[None, :], p_mult, g_mult)
            if a.glacier_snow_factor:
                p_mult = g_mult if a.gauge_rain else np.where(staked[None, :], 1.0, p_mult)
                if a.rain_grad or a.gauge_rain_only:
                    frac = snow_fraction(np.array(s["airtemp"][:], float) + offset[wet_file, m_file, cols],
                                         np.array(s["spechum"][:], float) * q_ratio[wet_file, m_file, cols],
                                         np.array(s["airpres"][:], float) * ratio["airpres"][None, :],
                                         a.temp_crit_rain, a.temp_range)
                    p_mult = (frac + p_mult * rain_grad[None, :] * (1.0 - frac) if a.gauge_rain_only
                              else p_mult * (1.0 + (rain_grad[None, :] - 1.0) * (1.0 - frac)))
            elif staked.any():
                frac = snow_fraction(np.array(s["airtemp"][:], float) + offset[wet_file, m_file, cols],
                                     np.array(s["spechum"][:], float) * q_ratio[wet_file, m_file, cols],
                                     np.array(s["airpres"][:], float) * ratio["airpres"][None, :],
                                     a.temp_crit_rain, a.temp_range)
                p_mult = np.where(staked[None, :], g_mult + (ratio["pptrate"][None, :] - g_mult) * frac * cover[m_file], p_mult)
            for name, v in s.variables.items():
                fill = v.getncattr("_FillValue") if "_FillValue" in v.ncattrs() else None
                o = d.createVariable(name, v.dtype, v.dimensions, zlib=True, complevel=4, fill_value=fill)
                o.setncatts({k: v.getncattr(k) for k in v.ncattrs() if k != "_FillValue"})
                x = v[:]
                if name == "airtemp":
                    x = x + offset[wet_file, m_file, cols]
                elif name == "spechum":
                    x = x * q_ratio[wet_file, m_file, cols]
                elif name == "windspd":
                    x = x * wind[m_file]
                elif name == "pptrate":
                    x = x * p_mult if "pptrate" in a.correct else x
                elif name in ratio:
                    x = x * ratio[name][None, :]
                o[:] = x

    with open(os.path.join(a.output, "corrections.csv"), "w") as fh:
        w = csv.writer(fh)
        types = ("dry", "wet")
        w.writerow(["hruId", "elevation_m", "SWRadAtm_ratio", "airpres_ratio", "pptrate_ratio", "stakes_used"]
                   + [f"airtemp_offset_{t}_K_{m:02d}" for t in types for m in range(1, 13)]
                   + [f"spechum_ratio_{t}_{m:02d}" for t in types for m in range(1, 13)])
        for j, h in enumerate(hru_ids):
            w.writerow([h, z[j], f"{ratio['SWRadAtm'][j]:.4f}", f"{ratio['airpres'][j]:.4f}",
                        f"{ratio['pptrate'][j]:.4f}", len(used[j])]
                       + [f"{offset[k, m, j]:.3f}" for k in (0, 1) for m in range(1, 13)]
                       + [f"{q_ratio[k, m, j]:.4f}" for k in (0, 1) for m in range(1, 13)])
        w.writerow([])
        w.writerow(["lapse_rate_K_per_km"] + [f"{1000 * lapse[m]:.2f}" for m in range(1, 13)])
        w.writerow(["wet_threshold_mm_per_h", f"{a.wet_threshold}"])
        w.writerow(["corrected", *a.correct])
        if a.precip_grad:
            w.writerow(["precipElevGrad_per_m", f"{gamma:.5f}"])
        if a.rain_grad:
            w.writerow(["rain_multiplier_above_gauges"] + [f"{x:.4f}" for x in rain_grad])
            w.writerow(["rain_grad_per_m", f"{g_rain:.5f}"])
        if a.glacier_snow_factor:
            w.writerow(["frozenPrecipMultip_glacier"] + [f"{glacier_factor[j]:.4f}" for j in range(nh)])
        if staked.any():
            w.writerow(["pptrate_stake_snowfall_weight"] + [f"{cover[m]:.3f}" for m in range(1, 13)])
        if gauge:
            w.writerow(["pptrate_gauge", f"{a.gauge_shield} shield, {gauge}"])
        for gz, n, r in gauge_sites:
            w.writerow([f"pptrate_gauge_{gz}m_by_month", f"{n} h"] + [f"{r[m]:.3f}" for m in range(1, 13)])
        if a.gauge_rain:
            for j, h in enumerate(hru_ids):
                w.writerow([f"pptrate_unstaked_hru{h}_by_month"] + [f"{gauge_month[m, j]:.3f}" for m in range(1, 13)])
        w.writerow(["windspd_ratio"] + [f"{wind[m]:.3f}" for m in range(1, 13)])
        w.writerow(["wind_exposure", f"{a.wind_exposure}", f"station {wz} m"])

    print("lapse rate (K/km) by month:", " ".join(f"{1000 * lapse[m]:.1f}" for m in range(1, 13)))
    print(f"wind x{a.wind_exposure} of the {wz} m station, by month:", " ".join(f"{wind[m]:.2f}" for m in range(1, 13)))
    if a.precip_grad:
        print(f"precipElevGrad {gamma:.5f} m-1 ({10000 * gamma:.0f}% per 100 m), fitted with the stake ratios")
    if a.glacier_snow_factor:
        print("frozenPrecipMultip of the glacier domains by HRU:", " ".join(f"{x:.3f}" for x in glacier_factor))
    if staked.any():
        print("stake multiplier weight on snowfall, by month:", " ".join(f"{cover[m]:.2f}" for m in range(1, 13)))
    if gauge:
        print(f"precipitation without stakes from the {a.gauge_shield}-shielded {gauge}")
    for gz, n, r in gauge_sites:
        print(f"{gz} m gauge over forcing, {n} h, by month:", " ".join(f"{r[m]:.2f}" for m in range(1, 13)))
    for j, h in enumerate(hru_ids):
        stk = (f", precip x{ratio['pptrate'][j]:.3f} from {len(used[j])} stake-years at "
               f"{min(s[0] for s in used[j]):.0f}-{max(s[0] for s in used[j]):.0f} m") if used[j] else (
               f", precip x{ratio['pptrate'][j]:.3f} from the gauge" if gauge else "")
        print(f"HRU {h} ({z[j]:.0f} m): SW x{ratio['SWRadAtm'][j]:.3f}, P x{ratio['airpres'][j]:.3f}{stk}")
        for k, t in enumerate(("dry", "wet")):
            print(f"    T offset by month, {t} (K) " + " ".join(f"{offset[k, m, j]:+.1f}" for m in range(1, 13)))
            print(f"    q ratio by month, {t}      " + " ".join(f"{q_ratio[k, m, j]:.2f}" for m in range(1, 13)))
    print(f"{len(files)} files written to {a.output}")


if __name__ == "__main__":
    main()
