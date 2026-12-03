#!/usr/bin/env python3
"""Trees on a domain's reach banks: per reach, the share of WorldCover tree (10) and shrub (20) cells and Meta's canopy height
(p50, p90, p99, share over 5 m) in the 0-10 m strip beyond each bank's channel edge, where a crown could overhang the water.

    bank_trees.py domains/slate_creek.yaml [--step 250]
"""
import argparse
import os
import sys

import geopandas as gpd
import numpy as np
from shapely.geometry import LineString, box

WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, WF)
import add_stream_grus as A
import stream_shade as S
from domain_config import load_config

p = argparse.ArgumentParser()
p.add_argument("domain")
p.add_argument("--step", type=float, default=250.)
p.add_argument("--strip", type=float, default=10.)
a = p.parse_args()
c = load_config(os.path.join(WF, a.domain))
crs = c["utm_crs"]
tiles = gpd.read_file(S.CHM_TILES)
lat_max, lon_min, lat_min, lon_max = (float(v) for v in c["bounding_box"].split("/"))
chm = [S.CHM.format(t) for t in tiles[tiles.intersects(box(lon_min, lat_min, lon_max, lat_max))].tile]
wc = S.worldcover_items((lon_min, lat_min, lon_max, lat_max))
to_ll = lambda g: gpd.GeoSeries([g], crs=crs).to_crs(4326).iloc[0]
print(f"{'reach':28s} {'tree':>5s} {'shrub':>5s} {'h p50':>6s} {'h p90':>6s} {'h p99':>6s} {'>5 m':>5s}")
for k, v in A.reaches(c, 0.001).items():
    line, width = A.gru_line(c, k), v["width"]
    cls, h = [], []
    for s in np.arange(a.step / 2, line.length, a.step):
        pt, ahead, behind = line.interpolate(s), line.interpolate(min(s + 10, line.length)), line.interpolate(max(s - 10, 0))
        dx, dy = ahead.x - behind.x, ahead.y - behind.y
        nx, ny = -dy / np.hypot(dx, dy), dx / np.hypot(dx, dy)
        for sgn in (1, -1):
            e0, e1 = width / 2, width / 2 + a.strip
            poly = gpd.GeoSeries([LineString([(pt.x + sgn * nx * e0, pt.y + sgn * ny * e0), (pt.x + sgn * nx * e1, pt.y + sgn * ny * e1)])],
                                 crs=crs).buffer(a.step / 2, cap_style=2).iloc[0]
            cls.append(S.sample_window(wc, to_ll(poly), 0)); h.append(S.sample_window(chm, to_ll(poly), 0))
    cls, h = np.concatenate(cls), np.concatenate(h).astype(float)
    print(f"{k} {c['grus'][k - 1]['name'][:26]:26s} {np.mean(cls == 10):5.2f} {np.mean(cls == 20):5.2f} {np.percentile(h, 50):6.1f} "
          f"{np.percentile(h, 90):6.1f} {np.percentile(h, 99):6.1f} {np.mean(h > 5):5.2f}")
