#!/usr/bin/env python3
"""Plot the balanced trials of the WY2006-2026 glacier runs against the gauge, the stakes and the WGMS estimates.

    plot_setup_runs.py <basin> <out.pdf> <case>:<name>:<sample>:<label> [...]

    ./plot_setup_runs.py wolverine figs/wolverine_best.pdf wolverine_added:calibration:459:added wolverine_general:calibration_rerun_nov11:396:general \
        temp:wolverine_stream_delta:stream_b_rerun:b432:"added, lake and delta"

A spec starting with temp: is a rerun of the stream case (case:rerun folder:sample folder suffix:label), whose reach
temperature at the gauge is drawn in rows (e), daily against the gauge's water temperature, and (f), its mean annual cycle.

Each trial is the output of runs/rerun_trials.py --aligned, with and without --calibration-years (see trial), so every
score and every simulated balance is the calibration driver's own (its evaluation group in the timestep file). Rows:
(a) daily discharge, with each trial's KGE; (b) its mean annual cycle on gauged days, each trial's glacier ice melt
shaded; (c) the seasonal glacier-wide balances the driver scored against the USGS stakes; (d) the annual balances it
scored against the WGMS annual mass-change estimates. Scores are calibration / held out, the calibration score in
parentheses where that target was not in the case's calibration (cases.yaml targets).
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
OBS = {"gulkana": ("data/domain_Gulkana/observations/calibration", "USGS_15478040_daily_flow.nc"),
       "wolverine": ("data/domain_Wolverine/observations/calibration", "USGS_15236900_daily_flow.nc")}
TEMP = {"gulkana": "USGS_15478040_daily_temperature.nc", "wolverine": "USGS_15236900_daily_temperature.nc"}
TEMP_COLORS = ["#7f7f7f", "#c0392b", "#9b59b6", "#16a085", "#e6a817", "#2e86c1", "#e84393"]  # the second spec, red, is the preferred setup
COLORS = ["#1b6ca8", "#e07b39", "#3a923a", "#9b59b6"]
START, HELD, END = "2005-10-01", "2015-10-01", "2026-09-30"  # run, held-out and end dates
WY_FIRST, WY_LAST = int(START[:4]) + 1, int(END[:4])  # the run's water years


def wyx(idx):
    """Dates as fractional water years centred on the year, so WY n spans n - 0.5 to n + 0.5 like its bar slot."""
    idx = pd.DatetimeIndex(idx)
    n = idx.year + (idx.month >= 10)
    beg = pd.to_datetime([f"{y - 1}-10-01" for y in n])
    end = pd.to_datetime([f"{y}-10-01" for y in n])
    return n - 0.5 + ((idx - beg) / (end - beg)).values


ROOM = []  # (axes, inches) to clear at the top of each panel for its legend, set after the layout


def room(fig):
    """Raise each listed panel's top so its legend gets that many inches above the data."""
    for ax, inches in ROOM:
        h = ax.get_window_extent().height / fig.dpi
        lo, hi = ax.get_ylim()
        ax.set_ylim(lo, lo + (hi - lo) * h / max(h - inches, 0.3 * h))
    ROOM.clear()


def wy_axis(ax):
    """The water-year axis the discharge and balance rows share."""
    ax.set_xlim(WY_FIRST - 0.5, WY_LAST + 0.5)
    ax.set_xticks(np.arange(WY_FIRST + WY_FIRST % 2, WY_LAST + 1, 2))
    ax.set_xticks(np.arange(WY_FIRST, WY_LAST + 1), minor=True)


def dates(d):
    """The time coordinate as dates, the time rounded to the hour first (SUMMA's stamps carry rounding)."""
    t = nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True)
    return pd.DatetimeIndex(pd.to_datetime(list(t)).round("h").strftime("%Y-%m-%d"))


def series(path, var):
    d = nc.Dataset(path)
    return pd.Series(np.ma.filled(d[var][:].astype(float), np.nan).squeeze(), index=dates(d))


def aligned(out):
    """The driver's aligned obs and sim of each target in a rerun's timestep file; a NaN sim (the driver could not
    score that observation) is kept, so the observation is still drawn."""
    h = nc.Dataset([f for f in glob.glob(os.path.join(out, "*_timestep.nc")) if "spinup" not in f][0])
    ev = {}
    for t, g in h["evaluation"].groups.items():
        ev[t] = pd.DataFrame({"obs": np.ma.filled(g["obs"][:].astype(float), np.nan),
                              "sim": np.ma.filled(g["sim"][:].astype(float), np.nan)}, index=dates(g)).dropna(subset=["obs"])
    return ev


def trial(case, name, sample):
    """Daily discharge and glacier ice melt (m3 s-1), and the scored pairs of each target: the calibration years'
    from the rerun over those years alone (sample_<n>_aligned_cal), as the search ran it, and the held-out years'
    from the rerun through them (sample_<n>_aligned), as calibrate.py evaluate ran it."""
    rerun = os.path.join(WORKFLOW, "runs", case, name if "_rerun" in name else f"{name}_rerun")  # a rerun folder, or its calibration
    out = os.path.join(rerun, f"sample_{sample}_aligned", "output")
    path = [f for f in glob.glob(os.path.join(out, "*_day.nc")) if "spinup" not in f][0]
    d = nc.Dataset(path)
    melt = np.ma.filled(d["scalarGlceMelt_mean"][:].astype(float), 0.0)  # m s-1 by HRU and domain, negative melting
    area = np.ma.filled(d["DOMarea_mean"][:].astype(float), 0.0)         # m2
    used = (melt > -9000) & (area > 0)                                   # -9999 marks a domain an HRU lacks
    melt, area = np.where(used, np.abs(melt), 0.0), np.where(used, area, 0.0)
    daily = pd.DataFrame({"Qice": (melt * area).sum((1, 2))}, index=dates(d))
    daily = daily[~daily.index.duplicated()]  # the run's last, partial day repeats the last date
    h = nc.Dataset(path.replace("_day.nc", "_timestep.nc"))
    th = pd.to_datetime(nc.num2date(h["time"][:], h["time"].units, only_use_cftime_datetimes=False,
                                    only_use_python_datetimes=True))
    hru_area = float(np.sum(nc.Dataset(os.path.join(WORKFLOW, "runs", case, "summa_inputs", "attributes.nc"))["HRUarea"][:]))
    q = pd.Series(np.ma.filled(h["averageRoutedRunoff"][:, 0].astype(float), np.nan) * hru_area, index=th.round("h"))
    q = q.resample("24h", offset="9h", label="right", closed="right").mean()  # the gauge's Alaska day, stamped at its end
    q.index = pd.to_datetime(q.index.strftime("%Y-%m-%d"))
    daily["Q"] = q.reindex(daily.index)
    cal, held = aligned(os.path.join(rerun, f"sample_{sample}_aligned_cal", "output")), aligned(out)
    ev = {t: pd.concat([cal[t][cal[t].index < HELD], held[t][held[t].index >= HELD]]) for t in held}
    return daily, ev


def reach_temperature(case, rerun, suffix):
    """Daily mean reach temperature at the gauge (deg C) of a stream-case rerun, over the gauge's Alaska days."""
    out = os.path.join(WORKFLOW, "runs", case, rerun, f"sample_{suffix}", "output")
    h = nc.Dataset([f for f in glob.glob(os.path.join(out, "*_timestep.nc")) if "spinup" not in f][0])
    th = pd.to_datetime(nc.num2date(h["time"][:], h["time"].units, only_use_cftime_datetimes=False,
                                    only_use_python_datetimes=True)).round("h")
    t = pd.Series(np.ma.filled(h["T_reach"][:, 0].astype(float), np.nan) - 273.15, index=th)
    t = t.resample("24h", offset="9h", label="right", closed="right").mean()
    t.index = pd.to_datetime(t.index.strftime("%Y-%m-%d"))
    return t


def kge(df):
    df = df.dropna()
    r = np.corrcoef(df.sim, df.obs)[0, 1]
    return 1 - np.sqrt((r - 1) ** 2 + (df.sim.std() / df.obs.std() - 1) ** 2 + (df.sim.mean() / df.obs.mean() - 1) ** 2)


def rmse(df):
    df = df.dropna()
    return np.sqrt(np.mean((df.sim - df.obs) ** 2))


def split(df, score):
    """A score over the calibration years and over the held-out years."""
    return score(df[df.index < HELD]), score(df[df.index >= HELD])


def targets(case):
    """The targets a case calibrates on (cases.yaml)."""
    spec = yaml.safe_load(open(os.path.join(WORKFLOW, "cases.yaml")))[case]
    return spec.get("targets", ["discharge", "mass_balance", "stream_temperature"])


def temp_held(case):
    """The first date a stream case holds out (cases.yaml evaluate)."""
    return str(yaml.safe_load(open(os.path.join(WORKFLOW, "cases.yaml")))[case]["evaluate"][0])


def bars(ax, sims, target, obs_label, title, seasonal=False, cases=None):
    """Grouped bars by water year, observed black and each trial beside it. Every observation is drawn, a trial's bar
    only where the driver scored it. Seasonal: winter solid, summer hatched over it (a summer gain stays visible), and
    the observed net of a year with both seasons marked, to compare with the annual row."""
    held = int(HELD[:4]) + 1
    wy = lambda idx: (idx - pd.Timedelta(days=45)).year + ((idx - pd.Timedelta(days=45)).month >= 10)  # a 1 Oct stamp or an early-Oct summer survey ends its year
    first, last = WY_FIRST, WY_LAST  # the run's water years, data or not, so the rows line up with (a)
    ax.axvspan(held - 0.5, last + 0.5, color="0.93", zorder=0)
    w = 0.8 / (len(sims) + 1)
    off = lambda k: (k - len(sims) / 2) * w
    summer = lambda idx: (idx.month >= 8) | (idx.month <= 1)  # surveys from August on close the summer
    def draw(x, v, k, c, label):
        v = v.dropna()
        s = summer(v.index) if seasonal else np.zeros(len(v), bool)
        ax.bar(wy(v.index[~s]) + off(k), v.values[~s], w, color=c, label=label)
        ax.bar(wy(v.index[s]) + off(k), v.values[s], w, color=c, hatch="////", edgecolor="white", lw=0)
    o = pd.concat([ev[target].obs for _, _, ev in sims]).groupby(level=0).first()  # every observation in the run
    draw(None, o, 0, "k", obs_label)
    for k, ((label, _, ev), c) in enumerate(zip(sims, COLORS), start=1):
        e = ev[target]
        cal, hold = split(e, rmse)
        cal = f"{cal:.0f}" if cases is None or target in targets(cases[k - 1]) else f"({cal:.0f})"
        draw(None, e.sim, k, c, f"{label}: RMSE {cal} / {hold:.0f} mm")
    if seasonal:
        n = o.groupby(wy(o.index)).agg(["sum", "count"])
        n = n[n["count"] == 2]["sum"]
        ax.plot(n.index + off(0), n.values, "_", color="#d62728", ms=9, mew=2, label="observed net")
    ax.axhline(0, color="k", lw=0.6)
    wy_axis(ax)
    ROOM.append((ax, 0.3))
    ax.text(WY_LAST + 0.4, 0.04, "held out", transform=ax.get_xaxis_transform(), color="grey", fontsize=8, ha="right")
    ax.legend(fontsize=8, loc="upper center", ncol=len(sims) + 2, framealpha=0.9)
    ax.set_ylabel("Balance (mm w.e.)")
    ax.set_title(title, loc="left", fontsize=10)


def main():
    basin, pdf, specs = sys.argv[1], sys.argv[2], [x.split(":") for x in sys.argv[3:]]
    temps = [x[1:] for x in specs if x[0] == "temp"]
    short = any(x[0] == "short" for x in specs)  # panels as low as the stream figures
    specs = [x for x in specs if x[0] != "short"]
    specs = [x for x in specs if x[0] != "temp"]
    folder, flow = OBS[basin]
    q = series(os.path.join(WORKFLOW, folder, flow), "q_obs")[START:END]
    sims = [(label, *trial(case, name, sample)) for case, name, sample, label in specs]

    rows = 6 if temps else 4
    fig, ax = plt.subplots(rows, 1, figsize=(10, (1.6 if temps or short else 3.5) * rows), gridspec_kw={"height_ratios": [1.1] + [1] * (rows - 1)})
    held = int(HELD[:4]) + 1
    ax[0].axvspan(held - 0.5, WY_LAST + 0.5, color="0.93", zorder=0)
    ax[0].plot(wyx(q.index), q.values, color="k", lw=0.8, label="USGS gauge")
    for (label, s, ev), c in zip(sims, COLORS):
        cal, hold = split(ev["discharge"], kge)
        ax[0].plot(wyx(s.index), s["Q"], color=c, lw=0.6, alpha=0.85, label=f"{label}: KGE {cal:.2f} / {hold:.2f}")
    wy_axis(ax[0])
    ax[0].text(WY_LAST + 0.4, 0.95, "held out", transform=ax[0].get_xaxis_transform(), color="grey", fontsize=8, ha="right", va="top")
    ax[0].set_ylabel("Discharge (m$^3$ s$^{-1}$)")
    ax[0].legend(fontsize=8, ncol=len(sims) + 1, loc="upper left")
    ax[0].set_title("(a) Daily discharge, WY2006–2026 (KGE calibration / held out)", loc="left", fontsize=10)

    doy = lambda x: x.groupby(x.index.day_of_year).mean()
    qo = doy(q)
    ax[1].plot(qo.index, qo.values, color="k", lw=1.5, label="USGS gauge")
    for (label, s, _), c in zip(sims, COLORS):
        a = s
        s = s.loc[q.dropna().index.intersection(s.index)]
        g = doy(s["Qice"])
        ax[1].fill_between(g.index, 0, g.values, color=c, alpha=0.2, lw=0, label=f"{label}: glacier ice melt")
        ax[1].plot(doy(s["Q"]).index, doy(s["Q"]).values, color=c, lw=1.2, label=label)
        ax[1].plot(doy(a["Q"]).index, doy(a["Q"]).values, color=c, lw=0.8, ls=":")  # over all days, the gauge's gaps too
    ticks = pd.date_range("2001-01-01", "2001-12-01", freq="MS")
    ax[1].set_xticks(ticks.day_of_year, ticks.strftime("%b"))
    ax[1].set_xlim(1, 365)
    ax[1].set_ylabel("Discharge (m$^3$ s$^{-1}$)")
    ROOM.append((ax[1], 0.16))
    ax[1].legend(fontsize=6.5, loc="upper left", ncol=2 * len(sims) + 1, borderaxespad=0.2, handlelength=1.5, columnspacing=1)
    ax[1].set_title("(b) Mean annual cycle, WY2006–2026: on gauged days (solid), over all days (dotted)", loc="left", fontsize=10)

    bars(ax[2], sims, "mass_balance", "USGS stakes",
         "(c) Seasonal balances by water year, winter solid and summer hatched (RMSE calibration / held out)",
         seasonal=True, cases=[x[0] for x in specs])
    bars(ax[3], sims, "wgms_amce", "WGMS estimate",
         "(d) Annual balances by water year (RMSE calibration / held out)", cases=[x[0] for x in specs])
    if temps:
        to = series(os.path.join(WORKFLOW, folder, TEMP[basin]), "t_obs").dropna()
        if to.max() > 200:
            to = to - 273.15
        tl = to.resample("D").mean()  # a missing day breaks the line
        ax[4].plot(wyx(tl.index), tl.values, color="k", lw=0.8, label="USGS gauge", zorder=5)
        cycles = []
        held_t = temp_held(temps[0][0])
        wy_t = int(held_t[:4]) + 1  # its first held-out water year
        setup_colour = lambda label, c: COLORS[1] if label.startswith("general") else COLORS[0] if label.startswith("added") and len(temps) <= 2 else c
        for (case, rerun, suffix, label), c in zip(temps, TEMP_COLORS):
            c = setup_colour(label, c)
            t = reach_temperature(case, rerun, suffix)
            cycles.append((t[f"{to.index.min().year}-01-01":f"{to.index.max().year}-12-31"], c, label))
            e = (t.reindex(to.index) - to).dropna()
            cal, hold = np.sqrt((e[e.index < held_t] ** 2).mean()), np.sqrt((e[e.index >= held_t] ** 2).mean())
            score = f"RMSE {cal:.2f} / {hold:.2f} K" if len(e[e.index >= held_t]) else f"RMSE {cal:.2f} K"
            t = t[START:END]
            if len(cycles) > 3:  # further options go in (f) only, with their score
                cycles[-1] = (*cycles[-1][:2], f"{label}: {score}")
                continue
            ax[4].plot(wyx(t.index), t.values, color=c, lw=0.5, label=f"{label}: {score}", zorder=4 if c in (TEMP_COLORS[1], COLORS[0]) else 3)
        if to.index.max() >= pd.Timestamp(held_t):
            ax[4].axvspan(wy_t - 0.5, WY_LAST + 0.5, color="0.93", zorder=0)
        wy_axis(ax[4])
        ROOM.append((ax[4], 0.16))
        ax[4].set_ylabel("Water temp. (°C)")
        ax[4].legend(fontsize=6.5, loc="upper left", ncol=len(ax[4].get_lines()), borderaxespad=0.2, handlelength=1.5, columnspacing=1)
        ax[4].set_title("(e) Daily water temperature at the gauge, stream-case reruns of the trials "
                        + (f"(RMSE WY2016–{wy_t - 2001} / WY{wy_t}–26)" if to.index.max() >= pd.Timestamp(held_t) else
                           f"(RMSE over {to.index.min():%b}–{to.index.max():%b %Y})"), loc="left", fontsize=10)
        years = to.groupby(to.index.day_of_year).size()
        kept = years.index[years >= min(3, years.max())]  # days of year the gauge holds in three years or more
        ax[5].plot(doy(to).reindex(kept).index, doy(to).reindex(kept).values, color="k", lw=1.5, label="USGS gauge", zorder=5)
        for t, c, label in cycles:
            on = doy(t.reindex(to.index)).reindex(kept)
            ax[5].plot(on.index, on.values, color=c, lw=1.2, label=label, zorder=4 if c in (TEMP_COLORS[1], COLORS[0]) else 3)
            ax[5].plot(doy(t).index, doy(t).values, color=c, lw=0.8, ls=":")  # over all days, the gauge's gaps too
        ax[5].set_xticks(ticks.day_of_year, ticks.strftime("%b"))
        ax[5].set_xlim(1, 365)
        lo, hi = min(np.nanmin(doy(to).reindex(kept)), *(np.nanmin(doy(t)) for t, _, _ in cycles)), \
            max(np.nanmax(doy(to).reindex(kept)), *(np.nanmax(doy(t)) for t, _, _ in cycles))
        ax[5].set_ylim(lo - 0.1 * (hi - lo), hi + 0.1 * (hi - lo))
        ax[5].set_ylabel("Water temp. (°C)")
        ax[5].legend(fontsize=6.5, loc="best", ncol=len(cycles) + 1, borderaxespad=0.2, handlelength=1.5, columnspacing=1)
        ax[5].set_title(f"(f) Mean annual cycle of water temperature, {to.index.min():%Y}" + (f"–{to.index.max():%Y}" if to.index.max().year > to.index.min().year else "") + ": on gauged days (solid), "
                        "over all days (dotted)", loc="left", fontsize=10)
    fig.tight_layout()
    room(fig)
    fig.savefig(pdf)
    print(f"wrote {pdf}")


if __name__ == "__main__":
    main()
