"""Rain and snow each HRU's upland receives in a Lemon run, 2010-2015 means (mm/yr). Usage: rain_snow.py CASE RUN_OUTPUT"""
import sys, glob, numpy as np, pandas as pd, netCDF4 as nc, xarray as xr
c, out = sys.argv[1], sys.argv[2]
fs = sorted(f for f in glob.glob(f"{c}/forcing/*.nc") if any(f"_{y}" in f for y in range(2010, 2016)))
ds = xr.open_mfdataset(fs, combine="by_coords", data_vars="minimal", coords="minimal", compat="override")
P = ds["pptrate"].sum("time").values * 3600 / 6
d = nc.Dataset([f for f in glob.glob(f"{out}/*_day.nc") if "spinup" not in f][0])
t = pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True)).round("D")
sel = np.asarray((t >= "2010-01-01") & (t <= "2015-12-31"))
sf = np.ma.filled(d["scalarSnowfall_mean"][sel, :, 0].astype(float), np.nan).sum(0) * 86400 / 6
fpm = np.asarray(nc.Dataset(glob.glob(f"{out}/*sample1_trialParams.nc")[0])["frozenPrecipMultip"][:])[0]
for h in range(len(P)):
    s = sf[h] / fpm[h]
    print(f"HRU{h+1}: forcing P {P[h]:5.0f} mm/yr; snowfall {sf[h]:5.0f}, rain {P[h]-s:5.0f}; forcing snow fraction {s/P[h]:.2f}, fpm {fpm[h]:.2f}")
