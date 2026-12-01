#!/usr/bin/env python3
"""Mean annual cycle of the reach temperature at the gauge, 2016-2026, on the gauge's days (solid) and all days (dotted), as Fig 2f.
Usage: cycle.py out.png label:name [label:name ...] (folders as compare.py)."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import compare as c

fig, ax = plt.subplots(figsize=(10, 3.2))
o = c.gauge()
oc = o.groupby(o.index.day_of_year).mean()
ax.plot(oc.index, oc.rolling(7, center=True, min_periods=1).mean(), color="black", lw=1.8, label="USGS gauge")
for spec, col in zip(sys.argv[2:], ["#7f7f7f", "#c0392b", "#9b59b6", "#16a085"]):
    label, name = spec.split(":")
    t = c.reach(label)[0]
    t = t[t.index >= "2016-01-01"]
    on = t[t.index.isin(o.index)]
    a = t.groupby(t.index.day_of_year).mean().rolling(7, center=True, min_periods=1).mean()
    ax.plot(a.index, a.values, color=col, lw=0.8, ls=":")
    g = on.groupby(on.index.day_of_year).mean().rolling(7, center=True, min_periods=1).mean()
    ax.plot(g.index, g.values, color=col, lw=1.4, label=name)
ax.set_xticks([1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335], ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
ax.set_xlim(1, 366); ax.set_ylim(-0.1, 3.5); ax.set_ylabel("Water temp. (°C)")
ax.legend(fontsize=8, loc="upper left", ncol=2)
ax.set_title("Wolverine trial 420, lake and delta: mean annual cycle 2016–2026, 7-day smoothed (solid gauged days, dotted all days)", fontsize=9)
fig.tight_layout(); fig.savefig(sys.argv[1], dpi=130)
