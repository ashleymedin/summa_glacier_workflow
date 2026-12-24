#!/usr/bin/env python3
"""Slate's forcing air at Coldfoot SNOTEL 958's height against its hourly record, WY2016-26, the correction fitted on WY2006-15: air_check.py RAW CORRECTED"""
import glob, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, xarray as xr
sys.path.insert(0, "."); from correct_forcing_to_station import read_station, along_elevation
st = read_station("data/domain_SlateCreek/observations/stations/326")["T"]
z = xr.open_dataset("data/domain_SlateCreek/settings/SUMMA/attributes.nc").elevation.values.astype(float)
for folder in sys.argv[1:]:
    d = [xr.open_dataset(f)[["airtemp", "pptrate"]].load() for f in sorted(glob.glob(folder + "/*.nc"))]
    T = np.concatenate([x.airtemp.values for x in d]); w = np.concatenate([x.pptrate.values for x in d]).mean(1) * 3600 > 0.1
    t = pd.DatetimeIndex(np.concatenate([x.time.values for x in d])).round("h"); h = ((t - pd.Timestamp("1900-01-01")) / pd.Timedelta("1h")).round().astype(int)
    b = pd.DataFrame({"e": along_elevation(z, T, 326) - 273.15 - np.array([st.get(i, np.nan) for i in h]), "wet": w, "m": t.month}, index=t)["2015-10-01":].dropna()
    print(folder.split("/")[-1], f"bias {b.e.mean():+.2f} RMSE {np.sqrt((b.e ** 2).mean()):.2f} wet-hour bias {b.e[b.wet].mean():+.2f}", "by month", b.e.groupby(b.m).mean().round(1).tolist(), "RMSE by month", (b.e ** 2).groupby(b.m).mean().pow(0.5).round(1).tolist())
