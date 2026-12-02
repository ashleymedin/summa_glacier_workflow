#!/usr/bin/env python3
"""Melt-out date (first spring day SWE < 1 mm after the peak) per HRU for Slate reruns, against the Coldfoot SNOTEL and MODIS basin melt-out.

    hru_meltout.py mc_added_fc_rerun:121 [run:trial ...]
"""
import json
import os
import sys

import netCDF4 as nc4
import numpy as np
import pandas as pd

WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
CASE = os.path.join(WF, "runs/slate_stream_short")
OBS = os.path.join(WF, "data/domain_SlateCreek/observations")


def model_swe(run, trial):
    out = os.path.join(CASE, run, f"sample_{trial}", "output")
    f = [x for x in os.listdir(out) if x.endswith("_day.nc") and "spinup" not in x][0]
    with nc4.Dataset(os.path.join(out, f)) as d:
        d.set_auto_mask(False)
        t = pd.to_datetime(nc4.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)).normalize()
        df = pd.DataFrame(d["scalarSWE_mean"][:, :, 0] if d["scalarSWE_mean"].ndim == 3 else d["scalarSWE_mean"][:], index=t, columns=d["hruId"][:])
    return df[~df.index.duplicated()]


def meltout(s):
    out = {}
    for y in range(2006, 2012):
        w = s[f"{y}-03-01":f"{y}-07-31"].dropna()
        if w.empty or w.max() < 5:
            out[y] = "-"
            continue
        after = w[w.index >= w.idxmax()]
        off = after[after < 1.0]
        out[y] = off.index[0].strftime("%m-%d") if len(off) else "-"
    return out




def snotel_series(code):
    j = json.load(open(os.path.join(OBS, "snotel/coldfoot_958_daily.json")))
    e = next(x for x in j[0]["data"] if x["stationElement"]["elementCode"] == code)
    return pd.Series({pd.Timestamp(v["date"]): v.get("value", np.nan) for v in e["values"]}, dtype=float)


def modis_meltout():
    m = pd.read_csv(os.path.join(OBS, "calibration/slatecreek_modis_sca_days.csv"), parse_dates=["date"]).set_index("date").sort_index()
    f = m.fsca.where(m.seen >= 0.7)
    out = {}
    for y in range(2006, 2012):
        off = f[f"{y}-04-01":f"{y}-07-15"].dropna()
        off = off[off < 0.5]
        out[y] = off.index[0].strftime("%m-%d") if len(off) else "-"
    return out


if __name__ == "__main__":
    rows = {"MODIS basin": modis_meltout(), "SNOTEL 326 m": meltout(snotel_series("WTEQ") * 25.4)}
    for arg in sys.argv[1:]:
        run, trial = arg.split(":")
        swe = model_swe(run, trial)
        for h in swe.columns:
            if h <= 9:
                rows[f"{trial} hru{h}"] = meltout(swe[h])
    print(pd.DataFrame(rows).T.to_string())
