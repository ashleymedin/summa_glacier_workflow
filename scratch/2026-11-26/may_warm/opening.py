#!/usr/bin/env python3
"""Lake, delta and gauge water temperature around the lake's opening (first spring day its water passes 0.5 degC), trial 79's
rerun given by label (default gwfix): per year the opening and ice-out dates, then means over 2016-2026 by days from opening,
against the USGS gauge, with the lake's share of the reach's inflow."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2026-11-13"))
import glob

import netCDF4 as nc4
import numpy as np
import pandas as pd
import lake_heat as lh

W = os.path.join(HERE, "..", "..", "..")
R = os.path.join(W, "runs/wolverine_stream_delta/stream_cheap_r9_rerun")
LAKE, DELTA, REACH = (0, 3), (0, 4), (3, 1)  # (HRU, domain) indices
LABEL = sys.argv[1] if len(sys.argv) > 1 else "gwfix"
tobs = lh.obs_series(os.path.join(W, "data/domain_Wolverine/observations/calibration/USGS_15236900_daily_temperature.nc"), "t_obs")
tobs = tobs - 273.15 if tobs.max() > 200 else tobs
tobs.index = tobs.index.normalize()
day, _ = lh.load(R, LABEL)
day.index = day.index.normalize()
with nc4.Dataset(glob.glob(os.path.join(R, f"sample_79_{LABEL}/output/*sample000001_day.nc"))[0]) as d:
    t = lh.times(d).normalize()
    g = lambda v, ix: pd.Series(np.ma.filled(np.asarray(d[v][:, ix[0], ix[1]], float), np.nan), t)
    df = pd.DataFrame({"lake": g("scalarStreamTemp_mean", LAKE) - 273.15, "delta": g("scalarStreamTemp_mean", DELTA) - 273.15,
                       "reach_in": g("scalarStreamLatInflowTemp_mean", REACH) - 273.15, "ice": g("scalarLakeIceThick_mean", LAKE),
                       "qlake": g("scalarStreamOutflow_mean", LAKE), "qin": g("scalarStreamLatInflow_mean", REACH)})
df = df.groupby(level=0).mean()
df["gauge"] = (day["T"] - 273.15).groupby(level=0).mean()
df["obs"] = tobs.groupby(level=0).mean()
df["lake_share"] = df.qlake / df.qin

rows, aligned = [], []
for y in range(2016, 2027):
    s = df[f"{y}-03-01":f"{y}-08-31"]
    w = s.index[s.lake > 0.5]
    if not len(w):
        continue
    o = w[0]
    ice_out = s.index[(s.index < o + pd.Timedelta("60D")) & (s.ice < 0.01) & (s.index > o - pd.Timedelta("60D"))]
    ob = s.obs.dropna()
    jump = ob.index[ob > 1.5]
    rows.append({"year": y, "opens": f"{o:%d %b}", "ice_out": f"{ice_out[0]:%d %b}" if len(ice_out) else "-",
                 "obs_first_>1.5C": f"{jump[0]:%d %b}" if len(jump) else "-",
                 "lake_+20d": round(s.lake[o:o + pd.Timedelta("20D")].mean(), 2), "delta_+20d": round(s.delta[o:o + pd.Timedelta("20D")].mean(), 2)})
    a = df[o - pd.Timedelta("30D"):o + pd.Timedelta("60D")].copy()
    a.index = (a.index - o).days
    aligned.append(a)
print(pd.DataFrame(rows).to_string(index=False))
m = pd.concat(aligned).groupby(level=0).mean()
bins = pd.cut(m.index, range(-30, 61, 10), right=False)
pd.set_option("display.width", 200)
print("\nmeans by days from the lake's opening")
print(m.groupby(bins, observed=True)[["obs", "gauge", "lake", "delta", "reach_in", "lake_share", "ice"]].mean().round(2))
