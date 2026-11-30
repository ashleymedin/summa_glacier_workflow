#!/usr/bin/env python3
"""Coldfoot SNOTEL (958, 326 m) against Slate Creek's HRU 7 (435 m): air temperature in the forcing, precipitation and SWE in
cheap_perched trial 89 (bedrockLyrs rerun, multipliers applied), and soil temperature at 5, 20 and 50 cm in the default run's
layers (slate_stream/default_routed). By water year and by month, WY2006-11."""
import json
import os
import sys

import netCDF4 as nc4
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slate_default import HERE, WF  # noqa: E402

HRU = 7
SNOTEL = os.path.join(WF, "data/domain_SlateCreek/observations/snotel/coldfoot_958_daily.json")


def snotel():
    cols = {}
    for e in json.load(open(SNOTEL))[0]["data"]:
        el = e["stationElement"]
        key = el["elementCode"] + (f"{-el['heightDepth']}" if el.get("heightDepth") else "")
        cols[key] = pd.Series({pd.Timestamp(v["date"]): v.get("value") for v in e["values"]}, dtype=float)
    d = pd.DataFrame(cols)
    for k in ("WTEQ", "SNWD", "PREC", "PRCP"):
        d[k] *= 25.4
    for k in [c for c in d if c.startswith(("TAVG", "STO"))]:
        d[k] = (d[k] - 32) / 1.8
    return d


def day_file(work):
    f = [x for x in os.listdir(os.path.join(work, "output")) if x.endswith("_day.nc") and "spinup" not in x][0]
    return os.path.join(work, "output", f)


def model_snow(work):
    with nc4.Dataset(day_file(work)) as d:
        d.set_auto_mask(False)
        t = pd.to_datetime(nc4.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)).normalize()
        h = list(d["hruId"][:]).index(HRU)
        return pd.DataFrame({"swe": d["scalarSWE_mean"][:, h, 0],
                             "precip": (d["scalarRainfall_mean"][:, h, 0] + d["scalarSnowfall_mean"][:, h, 0]) * 86400}, index=t).iloc[1:]


def forcing_air():
    lst = os.path.join(HERE, "slate_stream_lat", "summa_inputs", "forcingFileList.txt")
    fdir = os.path.join(HERE, "slate_stream_lat", "forcing")
    out = []
    for f in [l.strip().strip("'") for l in open(lst) if l.strip()]:
        with nc4.Dataset(os.path.join(fdir, f)) as d:
            t = pd.to_datetime(nc4.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)) - pd.Timedelta(hours=9)
            h = list(d["hruId"][:]).index(HRU)
            out.append(pd.Series(d["airtemp"][:, h] - 273.15, index=t))
    return pd.concat(out).resample("D").mean()


def soil(work):
    with nc4.Dataset(day_file(work)) as d:
        d.set_auto_mask(False)
        t = pd.to_datetime(nc4.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)).normalize()
        h = list(d["hruId"][:]).index(HRU)
        temp, z = d["mLayerTemp"][:, :, h, 0] - 273.15, d["mLayerHeight"][:, 1:, h, 0]
    rows = {}
    for i in range(1, len(t)):
        ok = (z[i] >= 0) & (z[i] < 1e3)
        rows[t[i]] = np.interp([0.05, 0.2, 0.5], z[i][ok], temp[i][ok])
    return pd.DataFrame(rows, index=["m5", "m20", "m50"]).T


def melt_out(swe, thresh=5.0):
    """First day of each spring after the year's peak with SWE under thresh (mm)."""
    out = {}
    for wy, s in swe.groupby(swe.index.year + (swe.index.month >= 10)):
        s = s.dropna()
        if s.empty or s.max() < 20:
            continue
        after = s[s.index >= s.idxmax()]
        gone = after[after < thresh]
        out[wy] = (gone.index[0] if len(gone) else pd.NaT, round(s.max()))
    return out


if __name__ == "__main__":
    pd.set_option("display.width", 220)
    o = snotel()["2005-10-01":"2011-09-30"]
    m = model_snow(os.path.join(HERE, "slate_stream_lat", "cheap_perched_rerun", "sample_89_bedrock"))["2005-10-01":"2011-09-30"]
    air = forcing_air()["2005-10-01":"2011-09-30"]
    wy = lambda s: s.groupby(s.index.year + (s.index.month >= 10))
    print("precipitation by water year (mm): SNOTEL gauge (PRCP) against HRU 7 with the multipliers")
    print(pd.DataFrame({"snotel": wy(o["PRCP"]).sum(min_count=300), "model": wy(m["precip"]).sum()}).round(0).T.to_string())
    mo, mm = melt_out(o["WTEQ"]), melt_out(m["swe"])
    print("\npeak SWE (mm) and melt-out date, SNOTEL | HRU 7")
    for y in sorted(set(mo) | set(mm)):
        a, b = mo.get(y, (pd.NaT, np.nan)), mm.get(y, (pd.NaT, np.nan))
        lag = (b[0] - a[0]).days if pd.notna(a[0]) and pd.notna(b[0]) else None
        print(f"WY{y}: snotel {a[1]} mm out {a[0].date() if pd.notna(a[0]) else '-'} | model {b[1]} mm out "
              f"{b[0].date() if pd.notna(b[0]) else '-'} | model later by {lag} d")
    ta = pd.DataFrame({"snotel": o["TAVG"], "forcing_hru7": air}).dropna()
    g = ta.groupby(ta.index.month).mean()
    print("\nair temperature by month (C), 2006-11: SNOTEL 326 m against the forcing at HRU 7 (435 m)")
    print(pd.concat([g, (g.forcing_hru7 - g.snotel).rename("forcing - snotel")], axis=1).round(2).T.to_string())
    s = soil(os.path.join(HERE, "slate_stream", "default_routed"))["2005-10-01":"2011-09-30"]
    so = o[["STO2", "STO8", "STO20"]].rename(columns={"STO2": "o5", "STO8": "o20", "STO20": "o50"})
    b = pd.concat([so, s], axis=1).dropna()
    print("\nsoil temperature by month (C), 2006-11: SNOTEL at 5/20/50 cm against the default run's HRU 7 (bigBuckt, summa_r10)")
    print(b.groupby(b.index.month).mean().round(1).T.to_string())
    print("\nyearly maximum at 50 cm (C): SNOTEL", wy(o["STO20"]).max().round(1).to_dict(), "| model", wy(s["m50"]).max().round(1).to_dict())
