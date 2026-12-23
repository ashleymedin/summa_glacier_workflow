#!/usr/bin/env python3
"""PRISM's 1981-2010 monthly normals and CHELSA's annual one at the gauges around Lemon Creek against what each caught (AWDB daily PRCPSA fetched 3 Dec, the airport's hourly record; no undercatch correction): gauges.py"""
import glob, json, numpy as np, pandas as pd, rasterio
P, C = rasterio.open("data/external/PRISM_AK/PRISM_ppt_ak_1981_2010.tif"), rasterio.open("data/external/CHELSA/CHELSA_bio12_1981-2010_V.2.1_LemonCreek.tif")
def snotel(s): v = [e for e in json.load(open(f"scratch/2026-12-03/lemon_forcing/prec_{s}.json"))[0]["data"] if e["stationElement"]["elementCode"] == "PRCPSA"][0]["values"]; q = pd.Series({x["date"]: x.get("value") for x in v}, dtype=float) * 25.4; q.index = pd.to_datetime(q.index); return q
a = pd.concat([pd.read_csv(f, usecols=["local_time", "Precip_Incremental"]) for f in sorted(glob.glob("data/domain_LemonCreek/observations/stations/6/LVL2/*.csv"))]); a = a.set_index(pd.to_datetime(a.local_time)).Precip_Incremental.groupby(lambda i: i.normalize()).sum(min_count=1)
def months(q): g = q.groupby([q.index.year, q.index.month]).agg(["mean", "count"]); g = g[g["count"] > 25]["mean"] * 30.44; return g.groupby(level=1).agg(["mean", "size"])
for nm, z, la, lo, q in (("Juneau airport", 6, 58.3566, -134.5640, a), ("Long Lake", 256, 58.186, -133.83217, snotel(1001)), ("Heen Latinee", 640, 58.69652, -134.86448, snotel(1270))):
    m = months(q); near = [np.array(next(P.sample([(lo + i / 120 + 360 * (P.bounds.left > 0), la + j / 120)])), float)[:12] for i in range(-2, 3) for j in range(-2, 3)]; near = np.array([x for x in near if x.min() > 0]); p = np.array(next(P.sample([(lo + 360 * (P.bounds.left > 0), la)])), float)[:12]; an = near.sum(1); o = m["mean"].values
    b = C.bounds; c = float(next(C.sample([(lo, la)]))[0]) if b.left < lo < b.right and b.bottom < la < b.top else np.nan
    print(f"{nm:15s} {z:4d} m caught {o.sum():.0f} mm ({m['size'].min()}+ yr) | PRISM {p.sum():.0f} x{p.sum() / o.sum():.2f}, cells within 2 km {an.min():.0f}-{an.max():.0f} | by month {(p / o).round(2).tolist()} | CHELSA {c:.0f}")
