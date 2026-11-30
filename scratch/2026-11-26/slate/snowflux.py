#!/usr/bin/env python3
"""Where HRU 7's winter snowfall goes in cheap_perched trial 89 (snowflux.sh): Oct-Mar sums (mm) of snowfall, canopy and
ground sublimation (negative is loss), unloading, throughfall snow and snow drainage, and the Apr 1 SWE and canopy ice;
also the barren upland HRUs 8 and 9 for comparison."""
import os
import sys

import netCDF4 as nc4
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slate_default import HERE  # noqa: E402
from snotel_compare import day_file  # noqa: E402

work = os.path.join(HERE, "slate_stream_lat", "cheap_perched_rerun", "sample_89_snowflux")
with nc4.Dataset(day_file(work)) as d:
    d.set_auto_mask(False)
    t = pd.to_datetime(nc4.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)).normalize()
    ids = list(d["hruId"][:])
    for hru in (7, 8, 9):
        h = ids.index(hru)
        g = lambda v, s=86400: pd.Series(d[v][:, h, 0] * s, index=t).iloc[1:]
        f = pd.DataFrame({"snowfall": g("scalarSnowfall_mean"), "canopy_subl": g("scalarCanopySublimation_mean"),
                          "ground_subl": g("scalarGroundSublimation_mean"), "unloading": g("scalarCanopySnowUnloading_mean"),
                          "throughfall_snow": g("scalarThroughfallSnow_mean"), "snow_drainage": g("scalarSnowDrainage_mean", 86400e3)})["2005-10-01":"2011-09-30"]
        c = f.index.month.isin([10, 11, 12, 1, 2, 3])
        wy = f.index.year + (f.index.month >= 10)
        tab = f[c].groupby(wy[c]).sum()
        a1 = (t.month == 4) & (t.day == 1)
        tab["SWE_Apr1"] = pd.Series(d["scalarSWE_mean"][a1, h, 0], index=t[a1].year)
        tab["canopyIce_Apr1"] = pd.Series(d["scalarCanopyIce_mean"][a1, h, 0], index=t[a1].year)
        print(f"\nHRU {hru}, Oct-Mar (mm)\n{tab.round(0).T.to_string()}")
