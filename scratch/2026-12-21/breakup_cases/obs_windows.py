#!/usr/bin/env python3
"""Salcha and Matanuska valley observation files for split scoring windows, as scratch/2026-11-25/lemon_obs_windows.py: _cal holds
discharge WY2006-15, _eval discharge WY2016-26 and temperature after WY2022 (the record starts 2015, so the stream cases calibrate
to WY2022), and Matanuska Glacier's WGMS annual balances _cal WY2006-14 and _eval from WY2015 (the end-of-year stamp of WY2015, 1 Oct, falls after its calibration years), as Lemon."""
import os, numpy as np, xarray as xr
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../data")
def keep(D, src, dst, var, first, last):
    with xr.open_dataset(f"{D}/{src}", decode_times=False) as d:
        d = d.load(); t = xr.decode_cf(d[["time"]]).time.values
        d[var] = d[var].where((t > np.datetime64(first)) & (t <= np.datetime64(last)))
        d[var].encoding = {"_FillValue": np.nan}; d.attrs["comment"] = str(d.attrs.get("comment", "")) + f"; kept {first} to {last}"
        d.to_netcdf(f"{D}/{dst}"); print(dst, int(np.isfinite(d[var]).sum()))
for dom, g in (("SalchaValley", "15484000"), ("MatanuskaValley", "15284000")):
    D = f"{W}/domain_{dom}/observations/calibration"; f, t = f"USGS_{g}_daily_flow", f"USGS_{g}_daily_temperature"
    keep(D, f + ".nc", f + "_cal.nc", "q_obs", "2005-10-01T09", "2015-10-01T09")
    keep(D, f + ".nc", f + "_eval.nc", "q_obs", "2015-10-01T09", "2026-08-01")
    keep(D, t + ".nc", t + "_eval.nc", "t_obs", "2022-10-01T09", "2026-08-01")
D = f"{W}/domain_MatanuskaValley/observations/calibration"
with xr.open_dataset(f"{D}/matanuska_wgms_amce.nc") as d:  # time stamps the end of each water year
    d = d.load(); t = d.time.values
    d.isel(time=(t > np.datetime64("2005-10-01")) & (t < np.datetime64("2015-10-01"))).to_netcdf(f"{D}/matanuska_wgms_amce_cal.nc")
    d.isel(time=t >= np.datetime64("2015-10-01")).to_netcdf(f"{D}/matanuska_wgms_amce_eval.nc")
    print("amce cal/eval", int((t <= np.datetime64("2015-10-01")).sum()), int((t > np.datetime64("2015-10-01")).sum()), t[:2])
