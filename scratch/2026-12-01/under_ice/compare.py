#!/usr/bin/env python3
"""Monthly reach temperature at the gauge, 2016-2026, of trial 420's delta-case reruns against the gauge, with RMSE to and from Oct 2022,
and the reach's ice and snow. Usage: compare.py label [label ...] (folders runs/wolverine_stream_delta/calibration_final_rerun/sample_420_<label>)."""
import glob, os, sys
import netCDF4 as nc
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
WORKFLOW = os.path.abspath(os.path.join(HERE, "../../.."))
RUNS = os.path.join(WORKFLOW, "runs/wolverine_stream_delta/calibration_final_rerun")
OBS = os.path.join(WORKFLOW, "data/domain_Wolverine/observations/calibration/USGS_15236900_daily_temperature.nc")
HELD = "2022-10-01"


def when(d):
    return pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))


def reach(label):
    out = os.path.join(RUNS, f"sample_420_{label}", "output")
    h = nc.Dataset([f for f in glob.glob(os.path.join(out, "*_timestep.nc")) if "spinup" not in f][0])
    t = pd.Series(np.ma.filled(h["T_reach"][:, 0].astype(float), np.nan) - 273.15, index=when(h).round("h"))
    t = t.resample("24h", offset="9h", label="right", closed="right").mean()  # the gauge's Alaska day, as plot_setup_runs.py
    t.index = pd.to_datetime(t.index.strftime("%Y-%m-%d"))
    d = nc.Dataset([f for f in glob.glob(os.path.join(out, "*_day.nc")) if "spinup" not in f][0])
    ix = [(i, j) for i in range(d["domType"].shape[0]) for j in range(d["domType"].shape[1]) if d["domType"][i, j] == 6][0]
    col = lambda v: pd.Series(np.ma.filled(d[v][:, ix[0], ix[1]].astype(float), np.nan) if v in d.variables else np.nan, index=when(d).normalize())
    return t, col("scalarLakeIceThick_mean"), col("scalarSWE_mean")


obs = nc.Dataset(OBS)
o = pd.Series(np.ma.filled(obs["t_obs"][:].astype(float), np.nan), index=when(obs).normalize()).dropna()
o = o[o.index >= "2016-01-01"]
rows, extra = {"gauge": o.groupby(o.index.month).mean()}, {}
for label in sys.argv[1:]:
    t, ice, swe = reach(label)
    t = t[t.index >= "2016-01-01"]
    rows[label] = t.groupby(t.index.month).mean()
    df = pd.DataFrame({"sim": t, "obs": o}).dropna()
    r = lambda x: np.sqrt(np.mean((x.sim - x.obs) ** 2))
    win = lambda s: s[(s.index >= "2016-01-01") & s.index.month.isin([1, 2, 3, 4])]
    extra[label] = f"RMSE {r(df[df.index < HELD]):.2f} / {r(df[df.index >= HELD]):.2f} K; Jan-Apr ice {win(ice).mean():.2f} m " \
                   f"(on {100 * (win(ice) > 0).mean():.0f}% of days), snow {win(swe).mean():.0f} mm"
print(pd.DataFrame(rows).T.round(2).to_string())
for k, s in extra.items():
    print(f"{k}: {s}")
