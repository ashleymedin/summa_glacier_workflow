#!/usr/bin/env python3
"""Sensitivity forcing: precipitation multiplied by a factor from MONTH_START-DAY to MONTH_END-DAY each year, all HRUs.

    spring_ppt.py <forcing dir> <output dir> <factor> [start MM-DD] [end MM-DD]
"""
import glob
import os
import sys

import pandas as pd
import xarray as xr

src, dst, fac = sys.argv[1], sys.argv[2], float(sys.argv[3])
start, end = (sys.argv[4:6] + ["04-01", "06-15"][len(sys.argv[4:6]):])
os.makedirs(dst, exist_ok=True)
for f in sorted(glob.glob(os.path.join(src, "*.nc"))):
    x = xr.open_dataset(f).load()
    md = pd.DatetimeIndex(x.time.values).strftime("%m-%d")
    sel = xr.DataArray((md >= start) & (md <= end), dims="time")
    x["pptrate"] = x.pptrate.where(~sel, x.pptrate * fac).astype(x.pptrate.dtype)
    x.attrs["Source"] = x.attrs.get("Source", "") + f"; pptrate x{fac} {start} to {end} (spring_ppt.py)"
    x.to_netcdf(os.path.join(dst, os.path.basename(f)))
