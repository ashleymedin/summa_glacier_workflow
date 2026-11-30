#!/usr/bin/env python3
"""Spring date the basin's snow-covered fraction first falls below 0.5, MODIS against reruns named on the command line as <case>/<rerun folder>/sample_<label>;
the model's fraction from SWE > 1 mm per HRU, area-weighted. Also the autumn date it first rises above 0.5."""
import os
import sys

import netCDF4 as nc4
import numpy as np
import pandas as pd

WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
RUN = os.path.join(WF, "runs")
MODIS = os.path.join(WF, "data/domain_SlateCreek/observations/calibration/slatecreek_modis_sca_days.csv")


def model_sca(s):
    work = os.path.join(RUN, s)
    f = [x for x in os.listdir(os.path.join(work, "output")) if x.endswith("_day.nc") and "spinup" not in x][0]
    with nc4.Dataset(os.path.join(work, "output", f)) as d, nc4.Dataset(os.path.join(work + "_settings", "attributes.nc")) as a:
        d.set_auto_mask(False)
        t = pd.to_datetime(nc4.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)).normalize()
        area = dict(zip(a["hruId"][:], a["HRUarea"][:]))
        w = np.array([area[i] for i in d["hruId"][:]])
        sca = (d["scalarSWE_mean"][:, :, 0] > 1.0) @ (w / w.sum())
    s = pd.Series(sca, index=t)
    return s[~s.index.duplicated()].iloc[1:]


def crossings(s):
    out = {}
    for y in range(2006, 2012):
        spring = s[f"{y}-04-01":f"{y}-07-15"].dropna()
        autumn = s[f"{y}-08-15":f"{y}-11-30"].dropna()
        off = spring[spring < 0.5]
        on = autumn[autumn > 0.5]
        out[y] = (off.index[0].strftime("%m-%d") if len(off) else "-", on.index[0].strftime("%m-%d") if len(on) else "-")
    return out


m = pd.read_csv(MODIS, parse_dates=["date"]).set_index("date").sort_index()
obs = crossings(m.fsca.where(m.seen >= 0.7))
labels = sys.argv[1:]
runs = {s: crossings(model_sca(s)) for s in labels}
print("melt-out (SCA<0.5) | snow-on (SCA>0.5): MODIS, then", ", ".join(labels))
for y in obs:
    print(y, obs[y][0], *[runs[s][y][0] for s in labels], "|", obs[y][1], *[runs[s][y][1] for s in labels])
for s in labels:
    lag = [(pd.Timestamp(f"{y}-{runs[s][y][0]}") - pd.Timestamp(f"{y}-{obs[y][0]}")).days for y in obs if "-" not in (runs[s][y][0][:1], obs[y][0][:1])]
    print(f"{s}: melt-out later than MODIS by {lag}, mean {np.mean(lag):.0f} d")
