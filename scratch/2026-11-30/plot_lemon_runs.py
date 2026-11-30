#!/usr/bin/env python3
"""Lemon Creek's balanced trials against the gauge, the stakes, WGMS and Hugonnet, as plot_setup_runs.py draws Wolverine and Gulkana,
for its three GRUs: discharge is the sum of the GRUs' routed runoff (no mizuRoute), the stakes and WGMS score Lemon Creek Glacier (G3),
and two more rows draw the annual mass change of Thomas (G1) and Ptarmigan (G2) Glaciers against Hugonnet et al., as the driver scores them:
water-year means of the cumulative change, departures from WY2006's.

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
from calibrate import periods  # noqa: E402

OBS = os.path.join(W, "data/domain_LemonCreek/observations/calibration")
HUG = {1: ("01506", "Thomas (G1)"), 2: ("01105", "Ptarmigan (G2)")}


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
    split = {t: P.HELD if t == "discharge" else str(pd.Timestamp(periods(case)[1]) + pd.Timedelta(days=1))[:10] for t in held}  # each target's own calibration years
    ev = {t: pd.concat([cal[t][cal[t].index < split[t]], held[t][held[t].index >= split[t]]]) for t in held}
    return daily, dmc, ev


def wy_mean(c):
    """Water-year means of a daily cumulative series, by water year."""
    c = c["2005-10-01":"2019-09-30"]
    return c.groupby(c.index.year + (c.index.month >= 10)).mean()


def hugonnet(g):
    """Hugonnet's water-year means of the cumulative change since 2000 (mm w.e.), by water year."""
    s = P.series(os.path.join(OBS, f"lemoncreek_hugonnet_{g}.nc"), "mb_obs")
    return pd.Series(s.values, index=s.index.year)  # stamped at the end of their water year


def geodetic(ax, sims, g, rgi, title):
    """Annual change of the water-year means, observed black and each trial beside it, with each trial's WY2006-19 rate and
    the RMSE of its departures from WY2006, the driver's score."""
    o = hugonnet(rgi)
    w = 0.8 / (len(sims) + 1)
    rate = lambda x: (x.iloc[-1] - x.iloc[0]) / (len(x) - 1)  # noqa: E731
    ax.bar(o.index[1:] - 0.4 + w / 2, o.diff().values[1:], w, color="k", label=f"Hugonnet et al.: {rate(o):.0f} mm yr$^{{-1}}$")
    for k, ((label, _, dmc, _), c) in enumerate(zip(sims, P.COLORS), start=1):
        m = wy_mean(dmc[g].cumsum())
        e = np.sqrt((((m - m.iloc[0]) - (o - o.iloc[0])).dropna() ** 2).mean())
        ax.bar(m.index[1:] - 0.4 + w / 2 + k * w, m.diff().values[1:], w, color=c, label=f"{label}: {rate(m):.0f} mm yr$^{{-1}}$, RMSE {e:.0f} mm")
    ax.axhline(0, color="k", lw=0.6)
    P.wy_axis(ax)
    lo, hi = ax.get_ylim(); ax.set_ylim(lo, hi + 0.4 * (hi - lo))
    ax.legend(fontsize=8, loc="upper center", ncol=len(sims) + 1, framealpha=0.9)
    ax.set_ylabel("Change (mm w.e.)")
    ax.set_title(title, loc="left", fontsize=10)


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
           "(c) Lemon Creek Glacier, seasonal balances, winter solid and summer hatched (RMSE WY2006–22 / WY2023–26)", seasonal=True, cases=cases)
    ax[2].text(2022.0, -250, "not scored", rotation=90, fontsize=6, color="#1b6ca8", ha="center", va="top")  # the summer 2022 survey ends after the calibration years and before the held-out file
    P.HELD = "2015-10-01"
    P.bars(ax[3], three, "wgms_amce", "WGMS estimate", "(d) Lemon Creek Glacier, annual balances (RMSE WY2006–15 / WY2016–26)", cases=cases)

    for k, (g, (rgi, name)) in enumerate(HUG.items()):
        geodetic(ax[4 + k], sims, g, rgi, f"({'ef'[k]}) {name.split()[0]} Glacier (G{g}), annual change of the water-year mean mass, WY2007–19 (Hugonnet, a target of both)")
    fig.tight_layout()
    fig.savefig(pdf)
    P.HELD = "2022-10-01"
    for (label, s, dmc, ev) in sims:
        on = s.loc[q.dropna().index.intersection(s.index)]
        print(label, "stakes split at WY2023", {t: tuple(round(x, 3) for x in P.split(ev[t], P.kge if t == "discharge" else P.rmse)) for t in ev},
              "volume", round(on.Q.sum() / q.loc[on.index].sum(), 3), "ice melt share Jun-Aug",
              round(on.Qice[on.index.month.isin([6, 7, 8])].sum() / on.Q[on.index.month.isin([6, 7, 8])].sum(), 3),
              {g: round((lambda m: (m.iloc[-1] - m.iloc[0]) / (len(m) - 1))(wy_mean(dmc[g].cumsum())), 0) for g in dmc}, "mm/yr WY2006-19 means")
    print("wrote", pdf)


if __name__ == "__main__":
    main()
