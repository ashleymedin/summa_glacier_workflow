"""Upland snow of each HRU in a Lemon run, by hruId: elevation, multiplier, 1 Apr SWE, median melt-out, 2010-15 rain and snowfall.
Usage: snow_hru.py CASE RUN_OUTPUT"""
import sys, glob, numpy as np, pandas as pd, netCDF4 as nc, xarray as xr
c, out = sys.argv[1], sys.argv[2]
a = nc.Dataset(f"runs/{c}/summa_inputs/attributes.nc"); aid = list(np.asarray(a["hruId"][:]))
el, ar = np.asarray(a["elevation"][:]), np.asarray(a["HRUarea"][:]) / 1e6
d = nc.Dataset([f for f in glob.glob(f"{out}/*_day.nc") if "spinup" not in f][0]); oid = np.asarray(d["hruId"][:]).astype(int)
t = pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True)).round("D")
tp = nc.Dataset(glob.glob(f"{out}/*sample1_trialParams.nc")[0]); tid = np.asarray(tp["hruId"][:]).astype(int); fpm = np.asarray(tp["frozenPrecipMultip"][:])[0]
fs = sorted(f for f in glob.glob(f"runs/{c}/forcing/*.nc") if any(f"_{y}" in f for y in range(2010, 2016)))
P = xr.open_mfdataset(fs, combine="by_coords", data_vars="minimal", coords="minimal", compat="override")["pptrate"].sum("time").values * 3600 / 6
sel = np.asarray((t >= "2010-01-01") & (t <= "2015-12-31"))
swe = np.ma.filled(d["scalarSWE_mean"][:, :, 0].astype(float), np.nan); sf = np.ma.filled(d["scalarSnowfall_mean"][:, :, 0].astype(float), np.nan)
for k, h in enumerate(oid):
    i = aid.index(h); f = fpm[list(tid).index(h)]
    s = pd.Series(swe[:, k], index=t); apr = s[(s.index.month == 4) & (s.index.day == 1)].mean()
    mo = []
    for y in range(2006, 2027):
        z = s[f"{y}-03-01":f"{y}-09-30"]; z = z[z < 1]; mo.append(z.index[0].day_of_year if len(z) else 999)
    snow = sf[sel, k].sum() * 86400 / 6
    print(f"HRU{h:2d} {el[i]:5.0f} m {ar[i]:5.2f} km2 fpm {f:4.2f} | 1Apr SWE {apr:6.0f} mm, melt-out median doy {np.median(mo):4.0f} | snowfall {snow:5.0f} rain {P[i]-snow/f:5.0f} mm/yr")
