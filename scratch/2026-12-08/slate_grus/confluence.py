#!/usr/bin/env python3
"""Slate Creek's GRUs, HRUs and reaches around the point nearest all three reaches (the confluence), to check the GRU edges there.

    confluence.py OUT.png [half width m]
"""
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))
import geopandas as gpd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import Point
from domain_config import load_config
from add_stream_grus import reach_parts
c = load_config("domains/slate_creek.yaml"); crs = c["utm_crs"]; p, n = c["project_dir"], c["domain"]
half = float(sys.argv[2]) if len(sys.argv) > 2 else 1500.0
g = gpd.read_file(f"{p}/shapefiles/catchment/{n}_GRUs.shp").to_crs(crs)
h = gpd.read_file(f"{p}/shapefiles/catchment/{n}_HRUs_elevation.shp").to_crs(crs)
fl = gpd.read_file(f"{p}/shapefiles/nhd.gpkg", layer="flowlines").to_crs(crs)
lines = [reach_parts({**c, "utm_crs": crs}, k)[0] for k in (1, 2, 3)]
cands = [Point(x) for l in lines for q in getattr(l, "geoms", [l]) for x in q.coords]
pt = min(cands, key=lambda q: sum(l.distance(q) for l in lines))
fig, ax = plt.subplots(figsize=(7, 7))
h.boundary.plot(ax=ax, color="g", lw=0.6); g.boundary.plot(ax=ax, color="k", lw=1.2); fl.plot(ax=ax, color="c", lw=0.5)
for i, l in enumerate(lines):
    gpd.GeoSeries([l]).plot(ax=ax, color=["navy", "purple", "orange"][i], lw=2, label=f"R{i + 1}")
for _, r in g.iterrows():
    for q in getattr(r.geometry, "geoms", [r.geometry]):
        rp = q.representative_point()
        if abs(rp.x - pt.x) < half and abs(rp.y - pt.y) < half:
            ax.annotate(f"G{r.GRU_ID}", (rp.x, rp.y), fontsize=9)
ax.set_xlim(pt.x - half, pt.x + half); ax.set_ylim(pt.y - half, pt.y + half); ax.legend()
fig.savefig(sys.argv[1], dpi=90)
print(pt, [round(l.distance(pt)) for l in lines])
