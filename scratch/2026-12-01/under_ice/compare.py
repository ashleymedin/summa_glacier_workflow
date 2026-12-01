#!/usr/bin/env python3
"""Monthly reach temperature at the gauge against the gauge's, with RMSE, and the reach's ice and snow over January-April, for
stream-case reruns. Wolverine: trial 420's delta case, 2016-2026, RMSE to and from Oct 2022. Gulkana: trial 440's fan, 2006, the
gauge's only record. Usage: compare.py [wolverine|gulkana] label [label ...] (folders <rerun>/sample_<trial>_<label>)."""
import glob, os, sys
import netCDF4 as nc
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
WORKFLOW = os.path.abspath(os.path.join(HERE, "../../.."))
BASINS = {"wolverine": ("runs/wolverine_stream_delta/calibration_final_rerun", "420", "Wolverine", "USGS_15236900", "2016-01-01", "2022-10-01"),
          "gulkana": ("runs/gulkana_stream/calibration_final_rerun", "440", "Gulkana", "USGS_15478040", "2005-10-01", None)}


def when(d):
    return pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True))


def gauge(basin="wolverine"):
    _, _, dom, site, start, _ = BASINS[basin]
    obs = nc.Dataset(os.path.join(WORKFLOW, f"data/domain_{dom}/observations/calibration/{site}_daily_temperature.nc"))
    o = pd.Series(np.ma.filled(obs["t_obs"][:].astype(float), np.nan), index=when(obs).normalize()).dropna()
    return o[o.index >= start]


def reach(label, basin="wolverine"):
    runs, trial = BASINS[basin][:2]
    out = os.path.join(WORKFLOW, runs, f"sample_{trial}_{label}", "output")
    h = nc.Dataset([f for f in glob.glob(os.path.join(out, "*_timestep.nc")) if "spinup" not in f][0])
    t = pd.Series(np.ma.filled(h["T_reach"][:, 0].astype(float), np.nan) - 273.15, index=when(h).round("h"))
    t = t.resample("24h", offset="9h", label="right", closed="right").mean()  # the gauge's Alaska day, as plot_setup_runs.py
    t.index = pd.to_datetime(t.index.strftime("%Y-%m-%d"))
    d = nc.Dataset([f for f in glob.glob(os.path.join(out, "*_day.nc")) if "spinup" not in f][0])
    ix = [(i, j) for i in range(d["domType"].shape[0]) for j in range(d["domType"].shape[1]) if d["domType"][i, j] == 6][0]
    col = lambda v: pd.Series(np.ma.filled(d[v][:, ix[0], ix[1]].astype(float), np.nan) if v in d.variables else np.nan, index=when(d).normalize())
    return t, col("scalarLakeIceThick_mean"), col("scalarSWE_mean")


def main():
    args = sys.argv[1:]
    basin = args.pop(0) if args and args[0] in BASINS else "wolverine"
    o, (_, _, _, _, start, held) = gauge(basin), BASINS[basin]
    end = "2006-10-01" if basin == "gulkana" else "2100-01-01"
    o = o[o.index < end]
    rows, extra = {"gauge": o.groupby(o.index.month).mean()}, {}
    for label in args:
        t, ice, swe = reach(label, basin)
        t = t[(t.index >= start) & (t.index < end)]
        rows[label] = t.groupby(t.index.month).mean()
        df = pd.DataFrame({"sim": t, "obs": o}).dropna()
        r = lambda x: np.sqrt(np.mean((x.sim - x.obs) ** 2))
        score = f"{r(df[df.index < held]):.2f} / {r(df[df.index >= held]):.2f}" if held else f"{r(df):.2f}"
        win = lambda s: s[(s.index >= start) & (s.index < end) & s.index.month.isin([1, 2, 3, 4])]
        extra[label] = f"RMSE {score} K; Jan-Apr ice {win(ice).mean():.2f} m (on {100 * (win(ice) > 0).mean():.0f}% of days), snow {win(swe).mean():.0f} mm"
    print(pd.DataFrame(rows).T.round(2).to_string())
    for k, s in extra.items():
        print(f"{k}: {s}")


if __name__ == "__main__":
    main()
