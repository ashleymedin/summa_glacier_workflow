#!/usr/bin/env python3
"""Copies of observation files with every value after 30 Sep 2015 missing (time axis kept), so a one-stage search scores that target on WY2006-15 only: mask_to2015.py FILE..."""
import sys
import xarray as xr
for p in sys.argv[1:]:
    with xr.open_dataset(p) as d:
        d = d.load()
    late = d.time > xr.DataArray(__import__("numpy").datetime64("2015-09-30T23:59"))
    for v in d.data_vars:
        if v != "time_bnds" and "time" in d[v].dims:
            d[v] = d[v].where(~late)
    d.to_netcdf(p.replace(".nc", "_to2015.nc"))
    print("wrote", p.replace(".nc", "_to2015.nc"))
