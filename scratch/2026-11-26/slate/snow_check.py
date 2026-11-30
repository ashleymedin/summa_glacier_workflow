#!/usr/bin/env python3
"""cheap_snow reruns (rerun_snow.sh) against Coldfoot SNOTEL at HRU 7: peak SWE and melt-out, snow depth, soil temperature at
5/20/50 cm, the Oct-Mar canopy budget; and the area-weighted domain storage (snow, canopy, soil, aquifer) seasonal cycle
against GRACE. Usage: snow_check.py 95 79"""
import os
import sys

import netCDF4 as nc4
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slate_default import HERE, WF  # noqa: E402
from snotel_compare import HRU, day_file, melt_out, snotel  # noqa: E402

GRACE = os.path.join(WF, "data/domain_SlateCreek/observations/calibration/slatecreek_grace_tws.nc")
K = slice("2005-10-01", "2011-09-30")
wy = lambda s: s.groupby(s.index.year + (s.index.month >= 10))


def load(work):
    d = nc4.Dataset(day_file(work))
    d.set_auto_mask(False)
    t = pd.to_datetime(nc4.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)).normalize()
    return d, t


def hru7(d, t):
    h = list(d["hruId"][:]).index(HRU)
    z, dz = d["mLayerHeight"][:, 1:, h, 0], d["mLayerDepth"][:, :, h, 0]
    snow = (z < 0) & (z > -1e3)
    temp = d["mLayerTemp"][:, :, h, 0] - 273.15
    soil = [np.interp([0.05, 0.2, 0.5], z[i][(z[i] >= 0) & (z[i] < 1e3)], temp[i][(z[i] >= 0) & (z[i] < 1e3)]) for i in range(1, len(t))]
    m = pd.DataFrame(soil, index=t[1:], columns=["m5", "m20", "m50"])
    m["swe"] = d["scalarSWE_mean"][1:, h, 0]
    m["depth_cm"] = np.where(snow, dz, 0).sum(1)[1:] * 100
    for k, v in (("snowfall", "scalarSnowfall"), ("canopy_subl", "scalarCanopySublimation"), ("unloading", "scalarCanopySnowUnloading")):
        m[k] = d[v + "_mean"][1:, h, 0] * 86400
    return m


def storage(d, t, work):
    """Area-weighted storage (mm): SWE, canopy ice, soil liquid and ice, aquifer."""
    with nc4.Dataset(os.path.join(work + "_settings", "attributes.nc")) as a:
        area = dict(zip(a["hruId"][:], a["HRUarea"][:]))
    ids = list(d["hruId"][:])
    w = np.array([area[i] for i in ids]) / sum(area[i] for i in ids)
    z, dz = d["mLayerHeight"][:, 1:, :, 0], d["mLayerDepth"][:, :, :, 0]
    soil = (z >= 0) & (z < 1e3)
    water = np.where(soil, dz * (d["mLayerVolFracLiq"][:, :, :, 0] * 1000 + d["mLayerVolFracIce"][:, :, :, 0] * 917), 0).sum(1)
    tot = d["scalarSWE_mean"][:, :, 0] + d["scalarCanopyIce_mean"][:, :, 0] + water + d["scalarAquiferStorage_mean"][:, :, 0] * 1000
    s = pd.Series(tot @ w, index=t).iloc[1:]
    return s[~s.index.duplicated()]


def grace():
    with nc4.Dataset(GRACE) as g:
        t = pd.to_datetime(nc4.num2date(g["time"][:], g["time"].units, only_use_cftime_datetimes=False))
        return pd.Series(g["tws_obs"][:], index=t)


if __name__ == "__main__":
    pd.set_option("display.width", 220)
    o = snotel()[K]
    mo = melt_out(o["WTEQ"])
    so = o[["STO2", "STO8", "STO20"]].rename(columns={"STO2": "o5", "STO8": "o20", "STO20": "o50"})
    go = grace()["2005-10-01":"2011-09-30"]
    print("GRACE seasonal cycle (mm, anomaly from the period mean)", (go.groupby(go.index.month).mean() - go.mean()).round(0).to_dict())
    for s in sys.argv[1:]:
        work = os.path.join(HERE, "slate_stream_lat", "cheap_snow_rerun", f"sample_{s}_snow")
        d, t = load(work)
        m = hru7(d, t)
        m = m[~m.index.duplicated()][K]
        print(f"\n===== trial {s} =====")
        mm = melt_out(m["swe"])
        for y in sorted(set(mo) | set(mm)):
            a, b = mo.get(y, (pd.NaT, np.nan)), mm.get(y, (pd.NaT, np.nan))
            lag = (b[0] - a[0]).days if pd.notna(a[0]) and pd.notna(b[0]) else None
            print(f"WY{y}: peak SWE snotel {a[1]} | model {b[1]} mm; model melt-out later by {lag} d")
        c = m.index.month.isin([10, 11, 12, 1, 2, 3])
        b = m[c][["snowfall", "canopy_subl", "unloading"]].groupby((m.index.year + (m.index.month >= 10))[c]).sum()
        b["subl_frac"] = -b.canopy_subl / b.snowfall
        print("Oct-Mar canopy budget at HRU 7 (mm)\n" + b.round(2).T.to_string())
        months = [11, 12, 1, 2, 3, 4]
        dep = pd.DataFrame({"snotel": (o["SNWD"] / 10).groupby(o.index.month).mean(), "model": m["depth_cm"].groupby(m.index.month).mean()}).loc[months]
        print("snow depth by month (cm)\n" + dep.round(0).T.to_string())
        st = pd.concat([so, m[["m5", "m20", "m50"]]], axis=1).dropna()
        print("soil temperature by month (C)\n" + st.groupby(st.index.month).mean().round(1).loc[[12, 1, 2, 3, 4, 5, 6]].T.to_string())
        sm = storage(d, t, work)[K]
        mon = sm.resample("MS").mean()
        print("domain storage seasonal cycle (mm, anomaly from the period mean)", (mon.groupby(mon.index.month).mean() - mon.mean()).round(0).to_dict())
