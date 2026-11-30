#!/usr/bin/env python3
"""Lemon observation files for split scoring windows: _cal holds discharge to WY2015, _eval discharge WY2016-20, temperature after WY2022, the balances from WY2022's summer survey on, which ends after the calibration years, and WGMS's annual balances of Thomas and Ptarmigan Glaciers
as the general setup's driver scores them, _cal WY2006-14 and _eval from WY2015 (the end-of-year stamp of WY2015, 1 Oct, falls after its calibration years) (15052000 departs from Mendenhall from WY2021)."""
import os, numpy as np, xarray as xr
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../data/domain_LemonCreek/observations/calibration")
def keep(src, dst, var, first, last):
    with xr.open_dataset(f"{D}/{src}", decode_times=False) as d:
        d = d.load(); t = xr.decode_cf(d[["time"]]).time.values
        d[var] = d[var].where((t > np.datetime64(first)) & (t <= np.datetime64(last)))
        d[var].encoding = {"_FillValue": np.nan}; d.attrs["comment"] = str(d.attrs.get("comment", "")) + f"; kept {first} to {last}"
        d.to_netcdf(f"{D}/{dst}"); print(dst, int(np.isfinite(d[var]).sum()))
f, t, b = "USGS_15052000_daily_flow", "USGS_15052000_daily_temperature", "lemoncreek_mass_balance_seasonal_2006"
keep(f + ".nc", f + "_cal.nc", "q_obs", "2005-10-01T09", "2015-10-01T09")
keep(f + ".nc", f + "_eval.nc", "q_obs", "2015-10-01T09", "2020-10-01T09")
keep(t + ".nc", t + "_eval.nc", "t_obs", "2022-10-01T09", "2026-08-01")
with xr.open_dataset(f"{D}/{b}.nc") as d: d.load().isel(time=d.time.values > np.datetime64("2022-10-01")).to_netcdf(f"{D}/{b}_eval.nc")
for g in ("01506", "01105"):  # time stamps the end of each water year
    with xr.open_dataset(f"{D}/lemoncreek_wgms_amce_{g}.nc") as d:
        d = d.load(); t = d.time.values
        d.isel(time=(t > np.datetime64("2005-10-01")) & (t < np.datetime64("2015-10-01"))).to_netcdf(f"{D}/lemoncreek_wgms_amce_{g}_cal.nc")
        d.isel(time=t >= np.datetime64("2015-10-01")).to_netcdf(f"{D}/lemoncreek_wgms_amce_{g}_eval.nc")
