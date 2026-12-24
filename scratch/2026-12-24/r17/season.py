#!/usr/bin/env python3
"""Mean annual cycle of daily discharge on gauged days, rounds 16 and 17's balanced picks against the gauge: season.py > season.txt, figs/season_r16_r17.png"""
import glob, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, netCDF4 as n, numpy as np, pandas as pd
D = os.path.dirname(os.path.abspath(__file__)); R = D.rsplit("/scratch/", 1)[0] + "/runs/"
C = {"Wolverine added-data": ("wolverine_added_10b/calibration_r16_rerun/sample_464", "wolverine_added_10b/calibration_r17_rerun/sample_423"),
     "Wolverine general": ("wolverine_general/calibration_r15_noflow_rerun/sample_392", "wolverine_general/calibration_r17_s43_rerun/sample_450"),
     "Gulkana added-data": ("gulkana_added_10b/calibration_r16_s43_rerun/sample_434", "gulkana_added_10b/calibration_r17_s43_rerun/sample_414"),
     "Gulkana general": ("gulkana_general/calibration_r16_rerun/sample_461", "gulkana_general/calibration_r17_rerun/sample_381")}
def load(d):
    f = [x for x in glob.glob(R + d + "_aligned/output/*_timestep.nc") if "spinup" not in x]
    g = n.Dataset(f[0])["evaluation"].groups["discharge"]
    t = pd.to_datetime([str(x) for x in n.num2date(g["time"][:], g["time"].units)], format="mixed").round("h").normalize()
    x = pd.DataFrame({k: np.ma.filled(g[k][:].astype(float), np.nan).ravel() for k in ("obs", "sim")}, index=t); return x[~x.index.duplicated()].dropna()
nse = lambda d: 1 - ((d.sim - d.obs) ** 2).sum() / ((d.obs - d.obs.mean()) ** 2).sum()  # noqa: E731
fig, ax = plt.subplots(2, 4, figsize=(17, 7.5), sharex=True, sharey="row")
for j, (c, p) in enumerate(C.items()):
    a = [load(q) for q in p]
    for i, (lab, w) in enumerate((("calibration, WY2006–15", lambda x: x[x.index < "2015-10-01"]), ("held out, WY2016 on", lambda x: x[x.index >= "2015-10-01"]))):
        for k, (x, col, r) in enumerate(zip(a, ("#1b6ca8", "#d1495b"), ("round 16", "round 17"))):
            x = w(x); m = x.groupby(x.index.dayofyear).agg(["mean", "size"]); s = x.groupby(x.index.dayofyear).mean().reindex(range(1, 366)).rolling(7, center=True, min_periods=1).mean()
            if k == 0: ax[i, j].plot(s.obs, color="k", lw=2, label="gauge")
            ax[i, j].plot(s.sim, color=col, lw=1.6, label=f"{r}, NSE {nse(x):.2f}"); q = x.groupby(x.index.month).sum(); print(f"{c:21s} {lab:24s} {r} NSE {nse(x):.3f} sim/gauge by month", (q.sim / q.obs).round(2).to_dict())
        ax[i, j].set_title(f"{c}\n{lab}", fontsize=10); ax[i, j].legend(fontsize=8, frameon=False); ax[i, j].set_xticks([1, 60, 121, 182, 244, 305], ["Jan", "Mar", "May", "Jul", "Sep", "Nov"]); ax[i, j].spines[["top", "right"]].set_visible(False)
for i in (0, 1): ax[i, 0].set_ylabel("discharge (m$^3$ s$^{-1}$), 7-day mean")
fig.tight_layout(); fig.savefig(D + "/figs/season_r16_r17.png", dpi=130)
