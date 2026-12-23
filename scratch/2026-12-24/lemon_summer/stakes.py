#!/usr/bin/env python3
"""Lemon Creek Glacier seasonal balances, model against USGS, mm: stakes.py <label>"""
import glob, sys; import netCDF4 as n, numpy as np, pandas as pd
F = lambda v: np.ma.filled(v[:].astype(float), np.nan); tm = lambda d, v="time": pd.to_datetime(n.num2date(d[v][:].ravel(), d["time"].units, only_use_cftime_datetimes=False))
y = n.Dataset([x for x in glob.glob(f"runs/lemon_stream_grus/onestage_rerun/sample_819_{sys.argv[1]}/output/*_day.nc") if "spinup" not in x][0]); g = pd.Series(F(y["basin__GlacierMassChange_mean"])[:, 2] * 86400, index=tm(y).normalize())
o = n.Dataset("data/domain_LemonCreek/observations/calibration/lemoncreek_mass_balance_seasonal_2006.nc"); b = tm(o, "time_bnds").values.reshape(-1, 2); m = F(o["mb_obs"])
R = pd.DataFrame([(str(a)[:10], str(c)[:10], v, g[a:c].sum() if c <= g.index[-1].to_datetime64() else np.nan) for (a, c), v in zip(b, m)], columns=["from", "to", "obs", "model"]); R["diff"] = R.model - R.obs; print(R.round(0).to_string()); R["summer"] = R["to"].str[5:7].astype(int).between(7, 11); R["cal"] = R["to"] < "2015-12"; print(R.groupby(["cal", "summer"])[["obs", "model", "diff"]].mean().round(0))
