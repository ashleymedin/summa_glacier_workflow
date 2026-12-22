#!/usr/bin/env python3
"""The discharge the figure scripts draw (averageRoutedRunoff x area) and Q_reach, each against the driver's scored series, for the aligned 16t reruns: check_q.py."""
import glob, sys
import netCDF4 as n, numpy as np, pandas as pd
sys.path.insert(0, "."); import plot_setup_runs as P
for r in ["wolverine_stream_delta", "wolverine_general_stream", "gulkana_stream", "gulkana_general_stream", "lemon_stream_grus", "lemon_general_stream", "slate_added_stream", "slate_general_stream"]:
    o = glob.glob(f"runs/{r}/onestage*_rerun/sample_*_aligned/output")[0]; h = n.Dataset([x for x in glob.glob(o + "/*_timestep.nc") if "spinup" not in x][0])
    t = pd.to_datetime(n.num2date(h["time"][:], h["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True)).round("h")
    a = n.Dataset(f"runs/{r}/summa_inputs/attributes.nc"); A = pd.Series(np.asarray(a["HRUarea"][:], float)).groupby(np.asarray(a["hru2gruId"][:]).astype(int)).sum()
    R = pd.Series((np.ma.filled(h["averageRoutedRunoff"][:].astype(float), np.nan) * A.loc[np.asarray(h["gruId"][:]).astype(int)].values).sum(1), index=t)
    k = int(np.argmax(h["upArea"][:])) if "upArea" in h.variables else -1; Q = pd.Series(np.ma.filled(h["Q_reach"][:].astype(float), np.nan).reshape(len(t), -1)[:, k], index=t)
    def day(s): s = s.resample("24h", offset="9h", label="right", closed="right").mean(); s.index = pd.to_datetime(s.index.strftime("%Y-%m-%d")); return s
    e = P.aligned(o); d = e["discharge"].dropna(); f = lambda s: P.nse(pd.DataFrame({"obs": d.obs, "sim": day(s).reindex(d.index)}))
    s = P.split(d, P.nse); c = P.split(P.aligned(o.replace("_aligned/", "_aligned_cal/"))["discharge"], P.nse)[0]
    print(f"{r:26s} driver mean {d.sim.mean():.2f}  routed runoff {day(R).reindex(d.index).mean():.2f}  Q_reach {day(Q).reindex(d.index).mean():.2f} | NSE driver {P.nse(d):.3f} runoff {f(R):.3f} Q_reach {f(Q):.3f} | cal {c:.2f} held {s[1]:.2f} | groups {[(g, int(v.sim.notna().sum())) for g, v in e.items()]}")
