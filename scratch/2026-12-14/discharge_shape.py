#!/usr/bin/env python3
"""Daily discharge, gauge vs pick reruns: mean annual cycle and NSE by season, plus each calibration year's Aug-Nov."""
import glob, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, netCDF4 as n, numpy as np, pandas as pd
R = "../../runs/"
CASES = {"Wolverine general": [("r15 with flow_low (467)", "wolverine_general/calibration_r15_nse_rerun/sample_467_aligned"), ("r15 no flow_low (392)", "wolverine_general/calibration_r15_noflow_rerun/sample_392_aligned")],
         "Lemon added": [("r12 (342)", "lemon_grus_snow/calibration_pm_s43_rerun/sample_342_aligned_cal"), ("r15 (396)", "lemon_grus_snow/calibration_r15_rerun/sample_396_aligned_cal")],
         "Lemon general": [("r12 (333)", "lemon_general_grus/calibration_r11_s43_rerun/sample_333_aligned_cal"), ("r15 (358)", "lemon_general_grus/calibration_r15_rerun/sample_358_aligned_cal")],
         "Slate": [("r12 (56)", "slate_stream_org_pfwd/calibration_r12_rerun/sample_56"), ("r13 (131)", "slate_stream_org_pfwd/calibration_r13_rerun/sample_131"),
                   ("r15 added (pick)", "slate_added_stream/stage2_r15_rerun/sample_1_r15"), ("r15 general (pick)", "slate_general_stream/stage2_r15_rerun/sample_1_r15")]}
def load(d):
    f = [x for x in glob.glob(R + d + "/output/*_timestep.nc") if "spinup" not in x][0]
    g = n.Dataset(f)["evaluation"].groups["discharge"]
    t = n.num2date(g["time"][:], g["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True)
    df = pd.DataFrame({"obs": np.ma.filled(g["obs"][:].astype(float), np.nan), "sim": np.ma.filled(g["sim"][:].astype(float), np.nan)},
                      index=pd.DatetimeIndex(pd.to_datetime(list(t)).round("h").strftime("%Y-%m-%d")))
    df = df[~df.index.duplicated()].dropna(); return df[(df.index >= "2005-10-01") & (df.index < "2015-10-01")]
nse = lambda d: 1 - ((d.sim - d.obs) ** 2).sum() / ((d.obs - d.obs.mean()) ** 2).sum()
cols = ["k", "#e07b39", "#1b6ca8", "#3a9d5d", "#9b59b6"]
data = {c: [(l, load(d)) for l, d in v] for c, v in CASES.items()}
for c, v in data.items():
    for l, d in v:
        s = {"NSE": nse(d), "NSE Jun-Aug": nse(d[d.index.month.isin([6, 7, 8])]), "NSE Sep-Nov": nse(d[d.index.month.isin([9, 10, 11])]),
             "NSE log": nse(np.log(d.clip(lower=1e-3))), "cv daily diff sim/obs Sep-Nov": d[d.index.month.isin([9, 10, 11])].diff().abs().mean().pipe(lambda x: x.sim / x.obs)}
        print(f"{c:18s} {l:22s} " + " ".join(f"{k} {x:.2f}" for k, x in s.items()))
years = range(2006, 2016)
fig, ax = plt.subplots(len(data), 1 + len(years), figsize=(30, 3 * len(data)), gridspec_kw={"width_ratios": [3] + [1] * len(years)})
for i, (c, v) in enumerate(data.items()):
    o = v[0][1].obs; a = ax[i, 0]
    a.plot(o.groupby(o.index.day_of_year).mean(), "k", lw=1.5, label="gauge")
    for j, (l, d) in enumerate(v): a.plot(d.sim.groupby(d.index.day_of_year).mean(), color=cols[j + 1], lw=1, label=f"{l} NSE {nse(d):.2f}")
    a.set_title(c, loc="left", fontsize=9); a.legend(fontsize=6); a.set_xlim(90, 335)
    for k, y in enumerate(years):
        b = ax[i, k + 1]; w = lambda d: d[(d.index >= f"{y}-08-01") & (d.index < f"{y}-12-01")]
        b.plot(w(o), "k", lw=1.2)
        for j, (l, d) in enumerate(v): b.plot(w(d.sim), color=cols[j + 1], lw=0.8)
        b.set_title(f"{y} Aug-Nov", fontsize=7); b.set_xticks([]); b.tick_params(labelsize=6)
fig.tight_layout(); fig.savefig(sys.argv[1], dpi=90); print("wrote", sys.argv[1])
