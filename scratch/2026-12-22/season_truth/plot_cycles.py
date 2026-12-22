#!/usr/bin/env python3
"""July's mean daily cycle of water temperature at three gauges, observed (USGS instantaneous values) and modelled, local standard time: plot_cycles.py <uv dir> <out.pdf>."""
import glob, sys
import netCDF4 as n, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
D, out = sys.argv[1:3]; plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#898781"})
dt = lambda d: pd.DatetimeIndex(pd.to_datetime(list(n.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True)))).round("h")
B = [("Wolverine: too cold by day only", "15236900", [("model (16t pick)", "wolverine_stream_delta/onestage_s43_rerun/sample_1048_heat", "#eb6834"), ("measured width, 11.5 m", "wolverine_stream_w/onestage_s43_rerun/sample_1048_heat", "#2a78d6")]),
     ("Lemon Creek: too cold at every hour", "15052000", [("model (16t pick)", "lemon_stream_grus/onestage_rerun/sample_819_heat", "#eb6834"), ("measured width, 16 m", "lemon_stream_grus_w/onestage_rerun/sample_819_heat", "#2a78d6")]),
     ("Slate Creek: peaks too early", "15564879", [("model (16t pick)", "slate_added_stream/onestage_rerun/sample_1125_heat", "#eb6834")])]
f, ax = plt.subplots(1, 3, figsize=(12, 3.4))
for a, (t, u, R) in zip(ax, B):
    o = []
    for p in sorted(glob.glob(f"{D}/uv_{u}_*.rdb")):
        x = pd.read_csv(p, sep="\t", comment="#", dtype=str).iloc[1:]; c = [k for k in x if k.endswith("_00010")]
        if c: o.append(pd.to_numeric(x.set_index(pd.to_datetime(x.datetime))[c].bfill(axis=1).iloc[:, 0], errors="coerce"))
    o = pd.concat(o).dropna(); o = o[~o.index.duplicated()]; o.index = o.index - pd.Timedelta("1h"); o = o[o.index.month == 7].resample("h").mean().dropna(); S = {"gauge": (o, "#0b0b0b")}  # summer clock to standard
    for l, r, c in R:
        k = n.Dataset([x for x in glob.glob(f"runs/{r}/output/*_timestep.nc") if "spinup" not in x][0]); s = pd.Series(np.ma.filled(k["T_reach"][:].astype(float), np.nan).reshape(len(k["time"]), -1)[:, -1] - 273.15, index=dt(k) - pd.Timedelta("10h")); S[l] = (s, c)
    i = set.intersection(*[set(v.dropna().index) for v, _ in S.values()]); i = pd.DatetimeIndex(sorted(i))
    for l, (v, c) in S.items(): m = v[i].groupby(i.hour).mean(); a.plot(m.index + .5, m, color=c, lw=2, label=l)
    a.set(xlabel="hour, Alaska standard time", xticks=range(0, 25, 6), xlim=(0, 24)); a.set_ylim(0 if "Slate" not in t else 6, None); y = a.get_ylim(); a.set_ylim(y[0], y[1] + .32 * (y[1] - y[0])); a.set_title(t, loc="left", fontsize=10); a.legend(frameon=False, fontsize=8, loc="upper left")
ax[0].set_ylabel("July water temperature (°C)"); f.tight_layout(); f.savefig(out, bbox_inches="tight"); f.savefig(out.replace(".pdf", ".png"), dpi=80, bbox_inches="tight")
