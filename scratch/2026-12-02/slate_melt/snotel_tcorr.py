#!/usr/bin/env python3
"""Slate forcing with air temperature shifted by the Coldfoot SNOTEL's monthly offset, a sensitivity test.

Offset per calendar month = mean daily SNOTEL TAVG (326 m) minus forcing at HRU 7 (435 m) carried to 326 m at 6.5 K/km,
WY2006-11 days (Alaska standard time). Added to every HRU and hour; specific humidity scaled to keep relative humidity.

    snotel_tcorr.py <forcing dir> <output dir> [--scale S]
"""
import argparse
import glob
import os

import numpy as np
import pandas as pd
import xarray as xr

from hru_meltout import snotel_series

p = argparse.ArgumentParser()
p.add_argument("forcing")
p.add_argument("output")
p.add_argument("--scale", type=float, default=1.0, help="multiply the offsets by this")
a = p.parse_args()
files = sorted(glob.glob(os.path.join(a.forcing, "*.nc")))
ds = xr.open_mfdataset(files, combine="by_coords", data_vars="minimal", coords="minimal", compat="override")
j = list(xr.open_dataset(files[0]).hruId.values.astype(int)).index(7)
t7 = ds.airtemp.isel(hru=j).to_series() - 273.15
t7.index = t7.index - pd.Timedelta(hours=9)
t7 = t7.resample("D").mean() + 0.0065 * (435 - 326)
obs = (snotel_series("TAVG") - 32) / 1.8
d = (obs - t7)["2005-10-01":"2011-12-31"].dropna()
off = d.groupby(d.index.month).mean() * a.scale
print("offset by month (K):", off.round(2).to_dict())
os.makedirs(a.output, exist_ok=True)


def esat(tk):
    tc = tk - 273.15
    return 611.2 * np.exp(17.67 * tc / (tc + 243.5))


for f in files:
    x = xr.open_dataset(f).load()
    dt = xr.DataArray(off.reindex(x.time.dt.month.values).values, dims="time")
    t0 = x.airtemp
    x["airtemp"] = (t0 + dt).astype(t0.dtype)
    x["spechum"] = (x.spechum * esat(x.airtemp) / esat(t0)).astype(x.spechum.dtype)
    x.attrs["Source"] = x.attrs.get("Source", "") + f"; airtemp + SNOTEL 958 monthly offset x{a.scale} (snotel_tcorr.py)"
    x.to_netcdf(os.path.join(a.output, os.path.basename(f)))
