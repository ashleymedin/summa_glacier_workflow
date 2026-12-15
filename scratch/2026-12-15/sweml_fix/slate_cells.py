#!/usr/bin/env python3
"""Yearly peak SWE of the three SWEML cells over Slate Creek against SNOTEL 958 and the gauge's Apr-Jun runoff."""
import glob
import numpy as np, pandas as pd, xarray as xr
sw = xr.open_mfdataset(sorted(glob.glob("data/external/SWEML/SWEML_AKCA_*.nc")), combine="by_coords").swe
o = pd.read_csv("data/external/SNOTEL_AK/958.csv", parse_dates=["date"]).set_index("date").swe_mm
cells = {"-150.25 (590 m, w .04)": -150.25, "-150.00 (738 m, w .62)": -150.0, "-149.75 (816 m, w .34)": -149.75}
c = {k: sw.sel(lat=67.25, lon=v, method="nearest").to_series() for k, v in cells.items()}
def peak(s, wy):
    s.index = pd.to_datetime(s.index); return s[f"{wy-1}-10-01":f"{wy}-07-31"].max()
print("WY   SNOTEL " + " ".join(f"{k:>24s}" for k in cells))
for wy in range(2005, 2021):
    print(wy, f"{peak(o, wy):6.0f}", " ".join(f"{peak(c[k], wy):24.0f}" for k in cells))
