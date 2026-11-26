#!/usr/bin/env python3
"""cheap_perched trials under bedrockLyrs and none (onoff_perched.sh): scores at the gauge, monthly means, and the basin's
yearly lateral soil flow, aquifer baseflow and ET (mm)."""
import os
import sys

import netCDF4 as nc4
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slate_default import HERE, reach_scores  # noqa: E402


def fluxes(work):
    f = [x for x in os.listdir(os.path.join(work, "output")) if x.endswith("_day.nc") and "spinup" not in x][0]
    with nc4.Dataset(os.path.join(work, "output", f)) as d:
        d.set_auto_mask(False)
        t = pd.to_datetime(nc4.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False))
        a = d["DOMarea_mean"][0, :, 0]
        a = np.where(a > 0, a, 0)
        w = a / a.sum()
        gw = a.reshape(len(d["gruId"][:]), -1).sum(1) / a.sum()  # the output holds each GRU's HRUs together
        df = pd.DataFrame({"lateral": (d["scalarSoilBaseflow_mean"][:, :, 0] * w).sum(1) * 86400e3,
                           "aquifer": (d["basin__AquiferBaseflow_mean"][:] * gw).sum(1) * 86400e3,
                           "ET": -(d["scalarTotalET_mean"][:, :, 0] * w).sum(1) * 86400}, index=t).iloc[1:]  # day 1 is a fill
    wy = df.index.year + (df.index.month >= 10)
    return df.groupby(wy).sum().loc[: wy[-1] - 1].round(0)


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    rows = []
    for s in (89, 93):
        for label in ("bedrock", "none"):
            work = os.path.join(HERE, "slate_stream_lat", "cheap_perched_rerun", f"sample_{s}_{label}")
            sc, clim = reach_scores("slate_stream_lat", work)
            sc["case"] = f"{s} {label}"
            rows.append(sc)
            print(f"\n== trial {s}, {label}\n{clim.round(2).T.to_string()}\n{fluxes(work).T.to_string()}")
    print("\n" + pd.concat(rows).round(3).to_string(index=False))
