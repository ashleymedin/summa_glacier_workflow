"""Lemon water-year flow at the gauge (obs vs sim, days both exist), with glacier melt, surface and aquifer by WY (mm over the basin).
Usage: annual.py RUN_OUTPUT"""
import sys, glob, os
import numpy as np, pandas as pd, netCDF4 as nc
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))
import plot_setup_runs as P
out = sys.argv[1]
qo = P.series(os.path.join(P.WORKFLOW, "data/domain_LemonCreek/observations/calibration/USGS_15052000_daily_flow.nc"), "q_obs")
h = nc.Dataset([f for f in glob.glob(f"{out}/*_timestep.nc") if "spinup" not in f][0])
th = pd.to_datetime(nc.num2date(h["time"][:], h["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True)).round("h")
g = int(np.argmax(np.asarray(h["upArea"][:])))
qs = pd.Series(np.ma.filled(h["Q_reach"][:, g, 0].astype(float), np.nan), index=th).resample("D").mean()
d = nc.Dataset([f for f in glob.glob(f"{out}/*_day.nc") if "spinup" not in f][0])
td = pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True)).round("D")
ga = np.asarray(d["basin__totalArea_mean"][0, :]) if "basin__totalArea_mean" in d.variables else None
df = pd.DataFrame({"obs": qo, "sim": qs}).dropna()
wy = df.index.year + (df.index.month >= 10)
y = df.groupby(wy).agg(["mean", "size"])
r = pd.DataFrame({"obs": y["obs"]["mean"], "sim": y["sim"]["mean"], "n": y["obs"]["size"]}); r["ratio"] = r.sim / r.obs
print(r.round(2).to_string())
