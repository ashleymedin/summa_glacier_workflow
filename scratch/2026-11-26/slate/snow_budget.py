#!/usr/bin/env python3
"""Where Slate Creek's HRU 7 snow goes: Coldfoot SNOTEL precipitation and April 1 SWE against snowfall, rainfall and April 1
SWE at HRU 7, in the default run and in cheap_perched trial 89, Oct-Mar and Apr-Sep, WY2006-11."""
import os
import sys

import netCDF4 as nc4
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slate_default import HERE  # noqa: E402
from snotel_compare import HRU, day_file, snotel  # noqa: E402


def model(work):
    with nc4.Dataset(day_file(work)) as d:
        d.set_auto_mask(False)
        t = pd.to_datetime(nc4.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)).normalize()
        h = list(d["hruId"][:]).index(HRU)
        return pd.DataFrame({"snowfall": d["scalarSnowfall_mean"][:, h, 0] * 86400, "rainfall": d["scalarRainfall_mean"][:, h, 0] * 86400,
                             "swe": d["scalarSWE_mean"][:, h, 0]}, index=t).iloc[1:]


k = slice("2005-10-01", "2011-09-30")
o = snotel()[k]
wy = o.index.year + (o.index.month >= 10)
cold = o.index.month.isin([10, 11, 12, 1, 2, 3])
rows = {"snotel precip Oct-Mar": o["PRCP"][cold].groupby(wy[cold]).sum(), "snotel precip Apr-Sep": o["PRCP"][~cold].groupby(wy[~cold]).sum(),
        "snotel SWE Apr 1": o["WTEQ"][(o.index.month == 4) & (o.index.day == 1)].groupby(wy[(o.index.month == 4) & (o.index.day == 1)]).mean()}
for name, work in (("default", os.path.join(HERE, "slate_stream", "default_routed")),
                   ("trial 89", os.path.join(HERE, "slate_stream_lat", "cheap_perched_rerun", "sample_89_bedrock"))):
    m = model(work)[k]
    w = m.index.year + (m.index.month >= 10)
    c = m.index.month.isin([10, 11, 12, 1, 2, 3])
    a1 = (m.index.month == 4) & (m.index.day == 1)
    rows[f"{name} snowfall Oct-Mar"] = m["snowfall"][c].groupby(w[c]).sum()
    rows[f"{name} rainfall Oct-Mar"] = m["rainfall"][c].groupby(w[c]).sum()
    rows[f"{name} precip Apr-Sep"] = (m["snowfall"] + m["rainfall"])[~c].groupby(w[~c]).sum()
    rows[f"{name} SWE Apr 1"] = m["swe"][a1].groupby(w[a1]).mean()
print(pd.DataFrame(rows).round(0).T.to_string())
