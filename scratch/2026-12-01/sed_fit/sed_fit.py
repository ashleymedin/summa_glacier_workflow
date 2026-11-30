#!/usr/bin/env python3
"""The global lake sediment (wetlandSedConc at each wetlandSettleVel) from Wolverine's lake area series, offline: trapped sediment
does not change the runoff, so a no-sediment run's daily basin area free of ice and lake inflow give the infilled full area for any
pair as SUMMA computes it (sediment capped at the basin's volume, full area (1-f)**wetlandInfillShape). The depth is the case's
wetlandMinDepth (the bed's). Fitted to the imagery's July-August median area by year from 2013, as infill_fit.py.

    ./sed_fit.py RUN_NOSED SETTINGS LAKE_DIR [--dom 0:3]
"""
import argparse
import glob
import os

import netCDF4 as nc4
import numpy as np
import pandas as pd

MONTHS = [7, 8]


def param(settings, name, default):
    for line in open(os.path.join(settings, "localParamInfo.txt")):
        if line.split("|")[0].strip() == name:
            return float(line.split("|")[1].replace("d", "e"))
    return default


def imagery(lake_dir):
    x = pd.concat([pd.read_csv(os.path.join(lake_dir, f), parse_dates=["date"]) for f in ("wolverine_lake_landsat.csv", "wolverine_lake_sentinel2.csv")])
    x = x[(x.bad < 0.05) & (x.snow < 0.5) & x.date.dt.month.isin(MONTHS) & (x.date.dt.year >= 2013)]
    x = x.groupby("date").water_km2.median()
    return x.groupby(x.index.year).median()


def infill(basin, qin, conc, settle, depth, shape):
    sed, full = 0.0, np.zeros(len(basin))
    for i, (b, q) in enumerate(zip(basin, qin)):
        if b > 0:
            a = b * max(1 - sed / (b * depth), 0) ** shape
            if q > 0:
                sed = min(sed + conc * q * 86400 * (1 - np.exp(-settle * a / q)), b * depth)
            full[i] = b * max(1 - sed / (b * depth), 0) ** shape
    return full


def main():
    p = argparse.ArgumentParser()
    p.add_argument("run")
    p.add_argument("settings")
    p.add_argument("lake_dir")
    p.add_argument("--dom", default="0:3")
    a = p.parse_args()
    h, k = (int(i) for i in a.dom.split(":"))
    depth, shape = param(a.settings, "wetlandMinDepth", 0.05), param(a.settings, "wetlandInfillShape", 1.0)
    out = sorted(glob.glob(os.path.join(a.run, "output", "*sample000001_day.nc")))[0]
    with nc4.Dataset(out) as d:
        t = pd.Timestamp("1990-01-01") + pd.to_timedelta(np.round(np.array(d["time"][:], float)), unit="s")
        g = lambda v: np.ma.filled(d[v][:, h, k].astype(float), np.nan)
        x = pd.DataFrame({"basin": g("scalarWetlandFullArea_mean"), "qin": g("scalarStreamLatInflow_mean")}, index=t).fillna(0)
    img = imagery(a.lake_dir)

    def yearly(full):
        s = pd.Series(full, index=x.index) / 1e6
        s = s[s.index.month.isin(MONTHS)]
        return s.groupby(s.index.year).median()

    def rmse(yr):
        e = (yr.reindex(img.index) - img).dropna()
        return np.sqrt((e ** 2).mean())

    print(f"depth {depth} m, infill shape {shape}; mean lake inflow {x.qin.mean():.2f} m3/s")
    free = yearly(x.basin.values)
    best = None
    rows = []
    for settle in (1e-5, 3e-5, 1e-4, 1e-3, 1.0):
        err, c = min((rmse(yearly(infill(x.basin.values, x.qin.values, c, settle, depth, shape))), c) for c in np.geomspace(3e-5, 3e-2, 41))
        rows.append((settle, c, err))
        print(f"wetlandSettleVel {settle:.0e} m/s: wetlandSedConc {c:.2e} ({c * 1600:.2f} kg/m3 at 1.6 t/m3), RMSE {err * 1e3:.1f}e-3 km2")
        best = min(best or (err, settle, c), (err, settle, c))
    err, settle, c = best
    fit = yearly(infill(x.basin.values, x.qin.values, c, settle, depth, shape))
    print("year   imagery  no sediment  fit")
    for y in range(2013, 2027):
        print(y, f"{img.get(y, np.nan):.4f}", f"{free.get(y, np.nan):.4f}", f"{fit.get(y, np.nan):.4f}")


if __name__ == "__main__":
    main()
