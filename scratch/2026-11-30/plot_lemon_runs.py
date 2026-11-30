#!/usr/bin/env python3
"""Lemon Creek's balanced trials against the gauge, the stakes, WGMS and Hugonnet, as plot_setup_runs.py draws Wolverine and Gulkana,
for its three GRUs: discharge is the sum of the GRUs' routed runoff (no mizuRoute), the stakes and WGMS score Lemon Creek Glacier (G3),
and two more rows draw WGMS's annual balances of Thomas (G1) and Ptarmigan (G2) Glaciers (cases.yaml wgms_gru) as (d) draws Lemon Creek Glacier's.

    plot_lemon_runs.py <out.pdf> <case>:<name>:<sample>:<label> [...]

Each trial needs runs/rerun_trials.py's plain rerun (daily output) and its --aligned reruns, with and without --calibration-years, labelled
aligned and aligned_cal (lemon_post.py makes them for the added-data trial, lemon_general_reruns.sh for the general one).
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

W = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, W)
import plot_setup_runs as P  # noqa: E402
sys.path.insert(0, os.path.join(W, "runs"))
from calibrate import case_spec, periods  # noqa: E402

OBS = os.path.join(W, "data/domain_LemonCreek/observations/calibration")
WGMS = {1: ("01506", "Thomas"), 2: ("01105", "Ptarmigan")}
_targets = P.targets
P.targets = lambda case: _targets(case) + ([f"wgms_amce_{g}" for g in case_spec(case).get("wgms_gru") or {}] if {"wgms_amce", "wgms_gru"} & set(_targets(case)) else [])


def trial(case, name, sample):
    """Daily discharge and glacier ice melt (m3 s-1) summed over the GRUs, each GRU's daily glacier mass change (kg m-2 d-1),
    and the driver's scored pairs, calibration years from the aligned_cal rerun, held-out years from the aligned one."""
    rerun = os.path.join(W, "runs", case, f"{name}_rerun")
    out = os.path.join(rerun, f"sample_{sample}_aligned", "output")
    day = [f for f in glob.glob(os.path.join(out, "*_day.nc")) if "spinup" not in f][0]
    d = nc.Dataset(day)
    melt = np.ma.filled(d["scalarGlceMelt_mean"][:].astype(float), 0.0)
    area = np.ma.filled(d["DOMarea_mean"][:].astype(float), 0.0)
    used = (melt > -9000) & (area > 0)
    idx = P.dates(d)
    daily = pd.DataFrame({"Qice": (np.where(used, np.abs(melt), 0) * np.where(used, area, 0)).sum((1, 2))}, index=idx)
    dmc = pd.DataFrame(np.ma.filled(d["basin__GlacierMassChange_mean"][:].astype(float), np.nan) * 86400.0, index=idx,
                       columns=np.asarray(d["gruId"][:]).astype(int))
    daily, dmc = daily[~daily.index.duplicated()], dmc[~dmc.index.duplicated()]
    with nc.Dataset(os.path.join(W, "runs", case, "summa_inputs", "attributes.nc")) as a:
        g_area = pd.Series(np.asarray(a["HRUarea"][:], float)).groupby(np.asarray(a["hru2gruId"][:]).astype(int)).sum()
    h = nc.Dataset(day.replace("_day.nc", "_timestep.nc"))
    th = pd.to_datetime(nc.num2date(h["time"][:], h["time"].units, only_use_cftime_datetimes=False, only_use_python_datetimes=True)).round("h")
    gids = np.asarray(h["gruId"][:]).astype(int)
    r = np.ma.filled(h["averageRoutedRunoff"][:].astype(float), np.nan)  # m s-1 by GRU
    q = pd.Series((r * g_area.loc[gids].values[None, :]).sum(1), index=th)
    q = q.resample("24h", offset="9h", label="right", closed="right").mean()  # the gauge's Alaska day, stamped at its end
    q.index = pd.to_datetime(q.index.strftime("%Y-%m-%d"))
    daily["Q"] = q.reindex(daily.index)
    cal, held = P.aligned(os.path.join(rerun, f"sample_{sample}_aligned_cal", "output")), P.aligned(out)
    split = {t: P.HELD if t == "discharge" or t.startswith("wgms_amce_") else str(pd.Timestamp(periods(case)[1]) + pd.Timedelta(days=1))[:10] for t in held}  # each target's own calibration years
    ev = {t: pd.concat([(c := cal.get(t, held[t]))[c.index < split[t]], held[t][held[t].index >= split[t]]]) for t in held}  # a target the calibration-years rerun lacks: the held-out rerun, which scores from the start
    for rgi, _ in WGMS.values():  # a rerun from before wgms_gru: the observations alone
        o = P.series(os.path.join(OBS, f"lemoncreek_wgms_amce_{rgi}.nc"), "mb_obs")[P.START:P.END]
        ev.setdefault(f"wgms_amce_{rgi}", pd.DataFrame({"obs": o, "sim": np.nan}))
    return daily, dmc, ev


def main():
    pdf, specs = sys.argv[1], [x.split(":") for x in sys.argv[2:]]
    q = P.series(os.path.join(OBS, "USGS_15052000_daily_flow.nc"), "q_obs")[P.START:P.END]
    sims = [(label, *trial(case, name, sample)) for case, name, sample, label in specs]
    cases = [x[0] for x in specs]
    fig, ax = plt.subplots(6, 1, figsize=(10, 2.3 * 6), gridspec_kw={"height_ratios": [1.1, 1, 1, 1, 1, 1]})
    held = int(P.HELD[:4]) + 1

    ax[0].axvspan(held - 0.5, P.WY_LAST + 0.5, color="0.93", zorder=0)
    ax[0].plot(P.wyx(q.index), q.values, color="k", lw=0.8, label="USGS gauge")
    for (label, s, _, ev), c in zip(sims, P.COLORS):
        cal, hold = P.split(ev["discharge"], P.kge)
        ax[0].plot(P.wyx(s.index), s["Q"], color=c, lw=0.6, alpha=0.85, label=f"{label}: KGE {cal:.2f} / {hold:.2f}")
    P.wy_axis(ax[0])
    ax[0].text(held - 0.35, 0.80, "held out", transform=ax[0].get_xaxis_transform(), color="grey", fontsize=8, va="top")
    ax[0].set_ylabel("Discharge (m$^3$ s$^{-1}$)")
    ax[0].legend(fontsize=8, ncol=len(sims) + 1, loc="upper left")
    ax[0].set_title("(a) Daily discharge, WY2006–2026 (KGE on the scored days: WY2006–15 / WY2016–20)", loc="left", fontsize=10)

    doy = lambda x: x.groupby(x.index.day_of_year).mean()  # noqa: E731
    qo = doy(q)
    ax[1].plot(qo.index, qo.values, color="k", lw=1.5, label="USGS gauge")
    for (label, s, _, _), c in zip(sims, P.COLORS):
        g = s.loc[q.dropna().index.intersection(s.index)]
        ax[1].fill_between(doy(g["Qice"]).index, 0, doy(g["Qice"]).values, color=c, alpha=0.2, lw=0, label=f"{label}: glacier ice melt")
        ax[1].plot(doy(g["Q"]).index, doy(g["Q"]).values, color=c, lw=1.2, label=label)
    ticks = pd.date_range("2001-01-01", "2001-12-01", freq="MS")
    ax[1].set_xticks(ticks.day_of_year, ticks.strftime("%b"))
    ax[1].set_xlim(1, 365)
    ax[1].set_ylabel("Discharge (m$^3$ s$^{-1}$)")
    lo, hi = ax[1].get_ylim(); ax[1].set_ylim(lo, hi + 0.3 * (hi - lo))
    ax[1].legend(fontsize=7, loc="upper left", ncol=3)
    ax[1].set_title("(b) Mean annual cycle on gauged days, WY2006–2026", loc="left", fontsize=10)

    three = [(label, s, ev) for label, s, _, ev in sims]
    P.HELD = "2022-10-01"  # the stakes are calibrated through WY2022
    P.bars(ax[2], three, "mass_balance", "USGS stakes",
           "(c) Lemon Creek Glacier, seasonal balances, winter solid and summer hatched (RMSE to winter 2022 / from summer 2022)", seasonal=True, cases=cases)
    P.HELD = "2015-10-01"  # WGMS stamps WY2015 on 1 Oct 2015, after the calibration years
    P.bars(ax[3], three, "wgms_amce", "WGMS estimate", "(d) Lemon Creek Glacier, annual balances (RMSE WY2006–14 / WY2015–25)", cases=cases)

    for k, (g, (rgi, name)) in enumerate(WGMS.items()):
        run = [(x, c) for x, c in zip(three, cases) if x[2][f"wgms_amce_{rgi}"].sim.notna().any()]  # a trial not yet rerun on wgms_gru: left out
        P.bars(ax[4 + k], [x for x, _ in run], f"wgms_amce_{rgi}", "WGMS estimate", f"({'ef'[k]}) {name} Glacier (G{g}), annual balances (RMSE WY2006–14 / WY2015–25)", cases=[c for _, c in run])
    fig.tight_layout()
    P.room(fig)
    fig.savefig(pdf)
    P.HELD = "2022-10-01"
    for (label, s, dmc, ev) in sims:
        on = s.loc[q.dropna().index.intersection(s.index)]
        print(label, "stakes split at WY2023", {t: tuple(round(x, 3) for x in P.split(ev[t], P.kge if t == "discharge" else P.rmse)) for t in ev},
              "volume", round(on.Q.sum() / q.loc[on.index].sum(), 3), "ice melt share Jun-Aug",
              round(on.Qice[on.index.month.isin([6, 7, 8])].sum() / on.Q[on.index.month.isin([6, 7, 8])].sum(), 3),
              {g: round(dmc[g]["2005-10-01":"2019-09-30"].sum() / 14, 0) for g in dmc}, "mm/yr WY2006-19")
    print("wrote", pdf)


if __name__ == "__main__":
    main()
