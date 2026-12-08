#!/usr/bin/env python3
"""Stream temperature and flow at the gauge, gauge against reruns, with the days the model is most too warm."""
import os, sys, glob
WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, WF)
import numpy as np, pandas as pd, netCDF4 as nc, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from plot_setup_runs import OBS, TEMP, series

def run(case, rerun, suf):
    f = [f for f in glob.glob(f"{WF}/runs/{case}/{rerun}/sample_{suf}/output/*_timestep.nc") if "spinup" not in f][0]
    h = nc.Dataset(f)
    t = pd.to_datetime(nc.num2date(h["time"][:], h["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True)).round("h")
    out = {}
    for k, v in h.variables.items():
        if k in ("T_reach", "Q_reach"):
            if v.dimensions[0] == "time":
                a = np.ma.filled(v[:].astype(float), np.nan).reshape(len(t), -1)
                s = pd.Series(a[:, 0], index=t).resample("24h", offset="9h", label="right", closed="right").mean()
                s.index = pd.to_datetime(s.index.strftime("%Y-%m-%d")); out[k] = s

    return pd.DataFrame(out)

basin, years = sys.argv[1], [int(y) for y in sys.argv[2].split(",")]
runs = {s.split(":")[2]: run(*s.split(":")) for s in sys.argv[3:]}
o = os.path.join(WF, OBS[basin][0])
to = series(os.path.join(o, TEMP[basin]), "t_obs").dropna(); to = (to - 273.15 if to.max() > 200 else to).resample("D").mean()
qo = series(os.path.join(o, OBS[basin][1]), "q_obs").resample("D").mean()
fig, ax = plt.subplots(2, len(years), figsize=(5 * len(years), 6), sharey="row", squeeze=False)
for j, y in enumerate(years):
    w = slice(f"{y}-02-01" if basin == "gulkana" else f"{y}-04-01", f"{y}-11-15")
    ax[0, j].plot(to[w], "k", label="gauge"); ax[1, j].semilogy(qo[w], "k")
    for n, d in runs.items():
        ax[0, j].plot(d.T_reach[w] - 273.15, lw=0.8, label=n)
        for k in d.columns.drop("T_reach"):
            ax[1, j].semilogy(d[k][w], lw=0.8, label=f"{n} {k}")
    ax[0, j].set_title(str(y)); ax[0, j].tick_params(axis="x", labelrotation=45); ax[1, j].tick_params(axis="x", labelrotation=45)
ax[0, 0].set_ylabel("water T (C)"); ax[1, 0].set_ylabel("flow (m3/s)"); ax[0, 0].legend(fontsize=7); ax[1, 0].legend(fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(os.path.dirname(__file__), f"{basin}.png"), dpi=120)
