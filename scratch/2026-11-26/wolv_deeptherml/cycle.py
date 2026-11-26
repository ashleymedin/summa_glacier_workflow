#!/usr/bin/env python3
"""Wolverine's mean annual cycle of gauge water temperature, 2016-2026, on stream trial 79 under each deep thermal option
(run.sh), drawn as panel (b) of wolverine_best.pdf: each calendar day's mean over the years, on gauged days (solid) and over
all days (dotted, where the gauge has no record)."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from plot import HERE, RUNS, RERUN, obs, sim  # noqa: E402


def by_day(s):
    """Each calendar day's mean over the years, on a 2001 axis (Feb 29 dropped)."""
    s = s[~((s.index.month == 2) & (s.index.day == 29))]
    m = s.groupby([s.index.month, s.index.day]).mean()
    m.index = [pd.Timestamp(2001, a, b) for a, b in m.index]
    return m.sort_index()


if __name__ == "__main__":
    o = obs()["2016-01-01":"2026-09-30"].dropna()
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ob = by_day(o)
    ax.plot(ob.index, ob.values, color="k", lw=1.6, label="USGS gauge")
    rows = []
    for label, name, col in RUNS:
        if not os.path.isdir(os.path.join(RERUN, f"sample_79_{label}", "output")):
            continue
        s = sim(label)["2016-01-01":"2026-09-30"]
        on = by_day(s.reindex(o.index))
        ax.plot(on.index, on.values, color=col, lw=1.2, label=name)
        ax.plot(by_day(s).index, by_day(s).values, color=col, lw=0.8, ls=":")
        rows.append(dict(option=name, **{f"{m:02d}": round(v, 2) for m, v in s.groupby(s.index.month).mean().items()}))
    ax.set_xlim(pd.Timestamp(2001, 1, 1), pd.Timestamp(2001, 12, 31))
    ax.xaxis.set_major_locator(matplotlib.dates.MonthLocator())
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b"))
    ax.set_ylabel("Water temperature (°C)")
    ax.set_title("Mean annual cycle of water temperature at the gauge, 2016–2026, stream trial 79: on gauged days (solid), "
                 "all days (dotted)", fontsize=9, loc="left")
    ax.legend(fontsize=7, loc="upper left", frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "wolverine_deeptherml_cycle.png"), dpi=150)
    fig.savefig(os.path.join(HERE, "wolverine_deeptherml_cycle.pdf"))
    print("monthly mean over all days, 2016-2026 (C):")
    print(pd.DataFrame(rows).to_string(index=False))
