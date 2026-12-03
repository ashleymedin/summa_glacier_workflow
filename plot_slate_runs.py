#!/usr/bin/env python3
"""Plot Slate Creek's balanced trials against the gauge, the Coldfoot SNOTEL and MODIS snow cover.

    plot_slate_runs.py [--no-held] <out.pdf> <case>:<rerun folder>:<sample folder suffix>:<label> [...]

    ./plot_slate_runs.py figs/slate_best.pdf slate_stream_canopy:mc_added_rerun:12_aligned:added \
        slate_stream_canopy:mc_general_rerun:40_aligned:general

Each trial is the output of runs/rerun_trials.py --aligned --targets discharge,stream_temperature,snotel_swe,modis_sca,
so every score is the calibration driver's own (its evaluation groups in the timestep file). Rows: (a) daily discharge at
the gauge's reach, each trial's KGE; (b) its mean annual cycle; (c) SWE of the forest HRU against SNOTEL 958 (Coldfoot);
(d) the basin's snow-covered fraction against MODIS MOD10A1F; (e) daily water temperature; (f) its mean annual cycle.
Scores are calibration / held out, in parentheses where that target was not in the trial's search (the label's setup, its first word).
--no-held: every year calibrated (calibrate.py --cal-end), one score each.
"""
import glob
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import netCDF4 as nc
import numpy as np
import pandas as pd
import yaml

WORKFLOW = os.path.dirname(os.path.abspath(__file__))
COLORS = ["#1b6ca8", "#e07b39", "#3a923a", "#9b59b6"]
SEARCHED = {"added": "snotel_swe", "general": "modis_sca"}  # each setup's snow target
ROWS = [("discharge", "kge", "Discharge (m$^3$ s$^{-1}$)", "USGS gauge"),
        ("snotel_swe", "kge", "SWE (mm)", "SNOTEL 958"),
        ("modis_sca", "rmse", "Snow cover (-)", "MODIS"),
        ("stream_temperature", "rmse", "Water temp. (°C)", "USGS gauge")]


def dates(g):
    t = nc.num2date(g["time"][:], g["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True)
    return pd.DatetimeIndex(pd.to_datetime(list(t)).round("h").strftime("%Y-%m-%d"))


def aligned(case, rerun, suffix):
    """The driver's aligned obs and sim of each target, by date."""
    out = os.path.join(WORKFLOW, "runs", case, rerun, f"sample_{suffix}", "output")
    h = nc.Dataset([f for f in glob.glob(os.path.join(out, "*_timestep.nc")) if "spinup" not in f][0])
    ev = {}
    for t, g in h["evaluation"].groups.items():
        df = pd.DataFrame({"obs": np.ma.filled(g["obs"][:].astype(float), np.nan),
                           "sim": np.ma.filled(g["sim"][:].astype(float), np.nan)}, index=dates(g))
        ev[t] = df[~df.index.duplicated()]
    return ev


def kge(df):
    df = df.dropna()
    r = np.corrcoef(df.sim, df.obs)[0, 1]
    return 1 - np.sqrt((r - 1) ** 2 + (df.sim.std() / df.obs.std() - 1) ** 2 + (df.sim.mean() / df.obs.mean() - 1) ** 2)


def rmse(df):
    df = df.dropna()
    return np.sqrt(np.mean((df.sim - df.obs) ** 2))


def main():
    args = [x for x in sys.argv[1:] if x != "--no-held"]
    pdf, specs = args[0], [x.split(":") for x in args[1:]]
    spec = yaml.safe_load(open(os.path.join(WORKFLOW, "cases.yaml")))[specs[0][0]]
    start, held, end = (pd.Timestamp(str(x)) for x in (spec["calibrate"][0], spec["evaluate"][0], spec["evaluate"][1]))
    if "--no-held" in sys.argv:
        held = end + pd.Timedelta(days=1)
    sims = [(label, aligned(case, rerun, suffix)) for case, rerun, suffix, label in specs]
    for _, ev in sims:
        for t in ev.values():
            if t.obs.mean() > 200 and "stream_temperature" in ev and t is ev["stream_temperature"]:
                t -= 273.15
    doy = lambda x: x.groupby(x.index.day_of_year).mean()
    ticks = pd.date_range("2001-01-01", "2001-12-01", freq="MS")

    fig, ax = plt.subplots(6, 1, figsize=(10, 12.5))
    panels = {0: ROWS[0], 2: ROWS[1], 3: ROWS[2], 4: ROWS[3]}
    titles = {0: "(a) Daily discharge at the gauge", 2: "(c) SWE of the forest HRU at the Coldfoot SNOTEL",
              3: "(d) Basin snow-covered fraction", 4: "(e) Daily water temperature at the gauge"}
    for i, (target, metric, ylabel, obs_label) in panels.items():
        a = ax[i]
        if held <= end:
            a.axvspan(held, end, color="0.93", zorder=0)
        o = sims[0][1][target].obs[start:end]
        line = o.asfreq("D")  # a missing day breaks the line
        if target == "modis_sca":
            a.plot(o.index, o.values, "k.", ms=1.5, label=obs_label, zorder=5)
        else:
            a.plot(line.index, line.values, color="k", lw=0.8, label=obs_label, zorder=5)
        for (label, ev), c in zip(sims, COLORS):
            e = ev[target][start:end]
            f = kge if metric == "kge" else rmse
            cal, hold = f(e[e.index < held]), (f(e[e.index >= held]) if held <= end else None)
            fmt = "{:.2f}"
            c_txt = fmt.format(cal)
            if target in SEARCHED.values() and SEARCHED.get(label.split()[0]) != target:
                c_txt = f"({c_txt})"
            score = f"{c_txt} / {fmt.format(hold)}" if held <= end else c_txt
            units = " K" if target == "stream_temperature" else ""
            a.plot(e.index, e.sim.values, color=c, lw=0.7, alpha=0.9, label=f"{label}: {metric.upper()} {score}{units}")
        a.set_xlim(start, end)
        a.set_ylabel(ylabel)
        for h in a.legend(fontsize=7.5, loc="upper left", ncol=min(len(sims) + 1, 3), framealpha=0.9).get_lines():
            h.set_linewidth(2)
        lo, hi = a.get_ylim()
        a.set_ylim(lo, hi + 0.3 * (hi - lo))
        if held <= end:
            a.text(0.995, 0.95, "held out", transform=a.transAxes, color="grey", fontsize=8, ha="right", va="top")
            a.set_title(f"{titles[i]} ({metric.upper()} calibration WY{start.year + 1}–{held.year} / held out "
                        f"{held:%b %Y}–{end:%b %Y})", loc="left", fontsize=10)
        else:
            a.set_title(f"{titles[i]} ({metric.upper()} WY{start.year + 1}–{end:%b %Y}, all calibrated)", loc="left", fontsize=10)

    for i, target, ylabel, title in ((1, "discharge", "Discharge (m$^3$ s$^{-1}$)", "(b) Mean annual cycle of discharge"),
                                     (5, "stream_temperature", "Water temp. (°C)", "(f) Mean annual cycle of water temperature")):
        a = ax[i]
        o = sims[0][1][target][start:end]
        a.plot(doy(o.obs).index, doy(o.obs).values, color="k", lw=1.5, label="USGS gauge")
        for (label, ev), c in zip(sims, COLORS):
            e = ev[target][start:end].dropna()
            a.plot(doy(e.sim).index, doy(e.sim).values, color=c, lw=1.2, label=label)
        a.set_xticks(ticks.day_of_year, ticks.strftime("%b"))
        a.set_xlim(1, 365)
        a.set_ylabel(ylabel)
        for h in a.legend(fontsize=7.5, loc="upper right").get_lines():
            h.set_linewidth(2)
        a.set_title(f"{title}, WY{start.year + 1} to {end:%b %Y}, on gauged days", loc="left", fontsize=10)
    fig.tight_layout()
    fig.savefig(pdf)
    print(f"wrote {pdf}")


if __name__ == "__main__":
    main()
