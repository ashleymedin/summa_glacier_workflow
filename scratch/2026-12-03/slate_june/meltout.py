#!/usr/bin/env python3
"""Spring melt-out by year: SNOTEL 958 against HRU 7, and each elevation band's model melt-out (SWE under 5 mm, area-weighted band mean)
against MODIS (band fSCA under 0.1), with the band's MODIS fSCA on 1 and 15 June.

    meltout.py <case>:<rerun>:<sample suffix>
"""
import os, sys
import netCDF4 as nc, numpy as np, pandas as pd
WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
D = os.path.dirname(os.path.abspath(__file__))
case, run, lab = sys.argv[1].split(":")
d = nc.Dataset(f"{WF}/runs/{case}/{run}/sample_{lab}/output/{case}_rank0001_sample000001_day.nc")
t = pd.DatetimeIndex(pd.to_datetime(nc.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False,
                                                only_use_python_datetimes=True))).normalize() - pd.Timedelta(days=1)
ids = list(d["hruId"][:])
att = nc.Dataset(f"{WF}/runs/{case}/{run}/sample_{lab}_settings/attributes.nc")
area = dict(zip(list(att["hruId"][:]), att["HRUarea"][:]))
swe = np.ma.filled(d["scalarSWE_mean"][:, :, 0].astype(float), np.nan)
BANDS = {1: [1, 4, 7], 2: [2, 5, 8], 3: [3, 6, 9]}
s = nc.Dataset(f"{WF}/data/domain_SlateCreek/observations/calibration/snotel_958_swe.nc")
st = pd.DatetimeIndex(pd.to_datetime(nc.num2date(s["time"][:], s["time"].units, only_use_cftime_datetimes=False,
                                                 only_use_python_datetimes=True))).normalize()
sn = pd.Series(np.ma.filled(s["swe_obs"][:].astype(float), np.nan), index=st)


def out(series, thr, y):  # first day after 1 Apr with the series under thr and staying there 5 days
    x = series[(series.index >= f"{y}-04-01") & (series.index <= f"{y}-08-01")].dropna()
    lo = (x < thr).astype(int).rolling(5).sum() == 5
    return (x.index[lo.values.argmax()] - pd.Timedelta(days=4)).strftime("%m-%d") if lo.any() else "-"


mod = {b: pd.read_csv(f"{D}/band{b}_modis_sca_days.csv", parse_dates=["date"]).set_index("date").sort_index().fsca for b in BANDS}
rows = []
for y in range(2006, 2012):
    r = {"year": y, "snotel": out(sn, 5, y), "HRU7": out(pd.Series(swe[:, ids.index(7)], index=t), 5, y)}
    for b, hs in BANDS.items():
        w = np.array([area[h] for h in hs])
        m = pd.Series((swe[:, [ids.index(h) for h in hs]] * w).sum(1) / w.sum(), index=t)
        r[f"b{b}_model"] = out(m, 5, y)
        r[f"b{b}_modis"] = out(mod[b], 0.1, y)
        r[f"b{b}_sca0601"] = round(float(mod[b].get(pd.Timestamp(f"{y}-06-01"), np.nan)), 2)
        r[f"b{b}_sca0615"] = round(float(mod[b].get(pd.Timestamp(f"{y}-06-15"), np.nan)), 2)
    rows.append(r)
print(pd.DataFrame(rows).set_index("year").to_string())
