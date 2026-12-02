"""Lemon gauge discharge (m3/s) and water temperature (C) by month, obs vs runs, overall (2018 on for T) and by water year.
Usage: monthly.py CASE/RERUN/sample_X [...] (relative to runs/)"""
import sys, os, glob
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))
import numpy as np, pandas as pd, netCDF4 as nc
import plot_setup_runs as P
OB = os.path.join(P.WORKFLOW, "data/domain_LemonCreek/observations/calibration")
def obs(fn):
    s = P.series(os.path.join(OB, fn), "q_obs" if "flow" in fn else "t_obs"); return s - 273.15 if s.max() > 200 else s
qo, to = obs("USGS_15052000_daily_flow.nc"), obs("USGS_15052000_daily_temperature.nc")
def sim(run):
    out = os.path.join(P.WORKFLOW, "runs", run, "output")
    h = nc.Dataset([f for f in glob.glob(os.path.join(out, "*_timestep.nc")) if "spinup" not in f][0])
    th = pd.to_datetime(nc.num2date(h["time"][:], h["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True)).round("h")
    case = run.split("/")[0]
    area = float(np.sum(nc.Dataset(os.path.join(P.WORKFLOW, "runs", case, "summa_inputs", "attributes.nc"))["HRUarea"][:]))
    r = {"Q": pd.Series(np.ma.filled(h["averageRoutedRunoff"][:, 0].astype(float), np.nan) * area, index=th)}
    if "T_reach" in h.variables:  # the gauge is the segment with the largest upstream area
        g = int(np.argmax(np.asarray(h["upArea"][:])))
        r["T"] = pd.Series(np.ma.filled(h["T_reach"][:, g].astype(float), np.nan) - 273.15, index=th)
        r["Q"] = pd.Series(np.ma.filled(h["Q_reach"][:, g, 0].astype(float), np.nan), index=th)
    for k in r:
        s = r[k].resample("24h", offset="9h", label="right", closed="right").mean(); s.index = pd.to_datetime(s.index.strftime("%Y-%m-%d")); r[k] = s
    return r
runs = sys.argv[1:]; S = {r: sim(r) for r in runs}
for var, o in (("Q", qo), ("T", to)):
    rows = {"obs": o}
    for i, r in enumerate(runs):
        if var in S[r]: rows[f"r{i}"] = S[r][var].reindex(o.index)
    df = pd.DataFrame(rows).dropna()
    if var == "T": df = df[df.index >= "2018-01-01"]
    print(f"\n== {var} monthly means, {df.index.min().date()}..{df.index.max().date()}")
    print(df.groupby(df.index.month).mean().round(2).T.to_string())
    y = df.assign(wy=df.index.year + (df.index.month >= 10), mo=df.index.month).groupby(["wy", "mo"]).mean()
    for i in range(len(runs)):
        k = f"r{i}"
        if k not in y: continue
        print(f"-- {k} {runs[i]}: {'sim/obs' if var == 'Q' else 'sim-obs'} by water year, months 4-10")
        v = (y[k] / y.obs) if var == "Q" else (y[k] - y.obs)
        print(v.unstack()[[m for m in range(4, 11) if m in v.unstack()]].round(2).to_string())
