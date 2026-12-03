#!/usr/bin/env python3
"""Give the forcing a station's share of wet days, keeping each HRU's monthly precipitation (frequency adaptation).

Per calendar month, the forcing's basin-mean daily precipitation is ranked and its driest days made dry until the share of
days over --threshold matches the station's over the fit years; each HRU's water from those days is put on the month's
remaining wet days in proportion to what they had, so every HRU keeps its monthly total and the hours of a wet day keep
their pattern. Days are local standard time (--utc-offset). The station is an AWDB daily JSON (SNOTEL; its 0.1 in steps
see only days over 2.5 mm, so it cannot tell drizzle) or an hourly station folder of acquire_station_weather.py (an ISD
airport's 0.01 in gauge does), its days counted where 20 or more hours report. Writes corrected copies of every monthly forcing file and
wet_days.csv (each month's station and forcing wet shares, before and after) to the output folder, with the forcing's
remap.csv, so build_cases.py can take the folder as a case's forcing (cases.yaml forcing: <folder name>).

    ./wet_day_correction.py data/domain_SlateCreek/forcing/SUMMA_input data/domain_SlateCreek/observations/stations/193:bettles \\
        data/domain_SlateCreek/forcing/SUMMA_input/wet_days_bettles --fit-years 2006 2011
"""
import argparse
import glob
import json
import os
import shutil

import netCDF4 as nc4
import numpy as np
import pandas as pd


def station_daily(spec, utc_offset):
    """Daily precipitation (mm) of an AWDB JSON or <stations>/<elevation>:<name> hourly LVL2 folder, local standard days."""
    if not spec.endswith(".json"):
        folder, name = spec.rsplit(":", 1)
        df = pd.concat(pd.read_csv(f) for f in sorted(glob.glob(os.path.join(folder, "LVL2", f"{name}_hourly_LVL2_*.csv"))))
        h = pd.Series(df.Precip_Incremental.values, index=pd.to_datetime(df.UTC_time) + pd.Timedelta(hours=utc_offset) - pd.Timedelta(hours=1))
        return h.resample("D").sum().where(h.resample("D").count() >= 20)
    j = json.load(open(spec))[0]["data"]
    el = next(e for e in j if e["stationElement"]["elementCode"] == "PRCP")
    return pd.Series({pd.Timestamp(v["date"]): v.get("value", np.nan) for v in el["values"]}) * 25.4  # in to mm


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("forcing", help="folder of monthly SUMMA forcing files")
    p.add_argument("station", help="an AWDB daily JSON with PRCP, or <stations>/<elevation>:<name> of hourly LVL2 files")
    p.add_argument("output", help="folder for the corrected files")
    p.add_argument("--threshold", type=float, default=0.25, help="a wet day's precipitation (mm)")
    p.add_argument("--fit-years", type=int, nargs=2, default=[2006, 2011], metavar=("FIRST", "LAST"))
    p.add_argument("--utc-offset", type=float, default=-9, help="the station's standard time (h)")
    a = p.parse_args()
    files = sorted(glob.glob(os.path.join(a.forcing, "*.nc")))
    parts = []
    for f in files:
        with nc4.Dataset(f) as d:
            t = pd.to_datetime(nc4.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False,
                                            only_use_python_datetimes=True))
            parts.append(pd.DataFrame(np.asarray(d["pptrate"][:]) * 3600., index=t))  # mm in each hour, by HRU
    hourly = pd.concat(parts)
    local_day = (hourly.index + pd.Timedelta(hours=a.utc_offset) - pd.Timedelta(hours=1)).normalize()  # hour-ending stamps
    daily = hourly.groupby(local_day).sum()
    basin = daily.mean(axis=1)
    sta = station_daily(a.station, a.utc_offset)
    fit = lambda s: s[(s.index.year >= a.fit_years[0]) & (s.index.year <= a.fit_years[1])]
    keep = pd.Series(1.0, index=daily.index)  # 0 on the days made dry
    rows = []
    for m in range(1, 13):
        s_m, f_m = fit(sta[sta.index.month == m]).dropna(), fit(basin[basin.index.month == m])
        target = float((s_m > a.threshold).mean())
        before = float((f_m > a.threshold).mean())
        cut = f_m.quantile(1 - target) if before > target else -np.inf  # days at or under it go dry
        dry = basin[(basin.index.month == m) & (basin <= cut)].index
        keep[dry] = 0.0
        after = float(((basin[basin.index.month == m] > a.threshold) & (keep[basin.index.month == m] > 0)).mean())
        rows.append(dict(month=m, station=round(target, 3), forcing=round(before, 3), corrected=round(after, 3), cut_mm=round(cut, 3)))
    # each HRU's month keeps its total: wet days scaled up by the water of the days made dry
    month = daily.index.to_period("M")
    tot = daily.groupby(month).transform("sum")
    wet = daily.mul(keep, axis=0)
    wet_tot = wet.groupby(month).transform("sum")
    scale = (tot / wet_tot.where(wet_tot > 0)).fillna(1.0).mul(keep, axis=0)
    scale[wet_tot.groupby(month).transform("sum").eq(0) & keep.eq(0).values[:, None]] = 1.0  # a month with no wet day left keeps its own
    hour_scale = scale.reindex(local_day).set_axis(hourly.index)
    os.makedirs(a.output, exist_ok=True)
    i = 0
    for f in files:
        out = os.path.join(a.output, os.path.basename(f))
        with nc4.Dataset(f) as src, nc4.Dataset(out, "w") as dst:
            dst.setncatts({k: src.getncattr(k) for k in src.ncattrs()})
            for name, dim in src.dimensions.items():
                dst.createDimension(name, None if dim.isunlimited() else len(dim))
            for name, var in src.variables.items():
                v = dst.createVariable(name, var.dtype, var.dimensions, fill_value=getattr(var, "_FillValue", None))
                v.setncatts({k: var.getncattr(k) for k in var.ncattrs() if k != "_FillValue"})
                v[:] = var[:]
            n = len(src["time"])
            dst["pptrate"][:] = np.asarray(src["pptrate"][:]) * hour_scale.iloc[i:i + n].to_numpy()
            dst.history = getattr(src, "history", "") + f"; wet_day_correction.py to {os.path.basename(a.station)}"
            i += n
    pd.DataFrame(rows).to_csv(os.path.join(a.output, "wet_days.csv"), index=False)
    if os.path.exists(os.path.join(a.forcing, "remap.csv")):
        shutil.copy(os.path.join(a.forcing, "remap.csv"), a.output)
    print(pd.DataFrame(rows).to_string(index=False))
    old, new = hourly.sum().sum(), sum(np.asarray(nc4.Dataset(os.path.join(a.output, os.path.basename(f)))["pptrate"][:]).sum() * 3600 for f in files)
    print(f"{len(files)} files -> {a.output}; total precipitation {old:.1f} -> {new:.1f} mm summed over HRUs")


if __name__ == "__main__":
    main()
