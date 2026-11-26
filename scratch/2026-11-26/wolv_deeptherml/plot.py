#!/usr/bin/env python3
"""Wolverine's gauge water temperature on stream trial 79 under each deep thermal option (run.sh), drawn as panel (e) of
wolverine_best.pdf: daily water temperature with RMSE over WY2016-22 and WY2023-26, and the mean error by month."""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import netCDF4 as nc4  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
WF = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(WF, "runs"))
from calibrate import CASES  # noqa: E402

RERUN = os.path.join(WF, "runs", "wolverine_stream_delta", "stream_cheap_r9_rerun")
RUNS = [("no_wind_air", "bedrockLyrs, water at the bedrock base (old)", "#1f77b4"),
        ("dt_bedrock_new", "bedrockLyrs, water at the soil base (entry 97)", "#d62728"),
        ("dt_none", "none", "#7f7f7f"),
        ("dt_aquiferTemp", "aquiferTemp", "#2ca02c"),
        ("dt_airTempGW", "airTempGW (default C_ATGW)", "#ff7f0e")]


def sim(label):
    out = os.path.join(RERUN, f"sample_79_{label}", "output")
    f = [x for x in os.listdir(out) if x.endswith("_timestep.nc") and "spinup" not in x][0]
    with nc4.Dataset(os.path.join(out, f)) as d:
        t = pd.to_datetime(nc4.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)) - pd.Timedelta(hours=9)
        s = pd.Series(np.ma.filled(d["T_reach"][:, 0], np.nan), index=t).resample("D").mean()
    return s - 273.15 if s.mean() > 200 else s


def obs():
    c = CASES["wolverine"]
    with nc4.Dataset(os.path.join(WF, c["obs"], c["temp"])) as d:
        t = (pd.to_datetime(nc4.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)) - pd.Timedelta(days=1)).normalize()
        return pd.Series(np.ma.filled(d["t_obs"][:].astype(float), np.nan).squeeze(), index=t)


if __name__ == "__main__":
    o = obs()
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(10, 6.2), gridspec_kw={"height_ratios": [2.2, 1]})
    x0, x1 = pd.Timestamp("2016-05-01"), pd.Timestamp("2026-10-31")
    ob = o[x0:x1]
    ax.plot(ob.asfreq("D").index, ob.asfreq("D").values, color="k", lw=1, label="USGS gauge")
    rows = []
    for label, name, col in RUNS:
        if not os.path.isdir(os.path.join(RERUN, f"sample_79_{label}", "output")):
            continue
        try:
            s = sim(label)
        except (OSError, IndexError):  # still running
            continue
        e = (s - o).dropna()
        r1 = np.sqrt((e["2015-10-01":"2022-09-30"] ** 2).mean())
        r2 = np.sqrt((e["2022-10-01":"2026-09-30"] ** 2).mean())
        ax.plot(s[x0:x1].index, s[x0:x1].values, color=col, lw=0.8, alpha=0.9, label=f"{name}: RMSE {r1:.2f} / {r2:.2f} K")
        m = e.groupby(e.index.month).mean()
        bx.plot(m.index, m.values, "o-", color=col, ms=3, lw=1)
        rows.append(dict(option=name, rmse_16_22=round(r1, 2), rmse_23_26=round(r2, 2),
                         **{pd.Timestamp(2000, k, 1).strftime("%b"): round(v, 2) for k, v in m.items()}))
    ax.set_xlim(x0, x1)
    ax.set_ylabel("Water temperature (°C)")
    ax.set_title("Daily water temperature at the gauge, stream trial 79 under each deep thermal option "
                 "(RMSE WY2016–22 / WY2023–26)", fontsize=9, loc="left")
    ax.legend(fontsize=7, loc="upper left", ncol=2, frameon=False)
    bx.axhline(0, color="k", lw=0.5)
    bx.set_xticks(range(1, 13), [pd.Timestamp(2000, k, 1).strftime("%b") for k in range(1, 13)])
    bx.set_ylabel("Mean error (K)")
    bx.set_title("Mean error by month on observed days, 2016–2026", fontsize=9, loc="left")
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "wolverine_deeptherml.png"), dpi=150)
    fig.savefig(os.path.join(HERE, "wolverine_deeptherml.pdf"))
    print(pd.DataFrame(rows).to_string(index=False))
