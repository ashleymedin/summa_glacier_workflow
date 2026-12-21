#!/usr/bin/env python3
"""G3 (Upper Matanuska) of matanuska.yaml: each starting glacier's area and lowest cell, and the 3DHP path down from it to R3."""
import os, sys
import geopandas as gpd
import numpy as np
import rasterio
from shapely.geometry import Point
HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, HERE)
from add_stream_grus import gru_line, start_ice
from domain_config import load_config
c = load_config(os.path.join(HERE, "domains/matanuska.yaml")); crs = c["utm_crs"]; p = c["project_dir"]
gru = gpd.read_file(f"{p}/shapefiles/catchment/{c['domain']}_GRUs.shp").to_crs(crs).set_index("GRU_ID").loc[3].geometry
ice = start_ice(c).intersection(gru)
r3 = gru_line(c, 3)
print("R3", round(r3.length), r3.geom_type, [round(q.length) for q in getattr(r3, "geoms", [r3])], [[round(v) for v in q.coords[0]] for q in getattr(r3, "geoms", [r3])])
fl = gpd.read_file(f"{p}/shapefiles/3dhp.gpkg", layer="flowlines").to_crs(crs)
print([f for f in fl.columns if "hydro" in f or "seq" in f])
dem = rasterio.open(f"{p}/attributes/elevation/dem/domain_{c['domain']}_elv.tif")
polys = sorted(getattr(ice, "geoms", [ice]), key=lambda g: -g.area)[:6]
for g in polys:
    pts = [g.exterior.interpolate(f, normalized=True) for f in np.linspace(0, 1, 400)]
    ll = gpd.GeoSeries(pts, crs=crs).to_crs(dem.crs)
    z = np.array([v[0] for v in dem.sample([(q.x, q.y) for q in ll])], float)
    lo = pts[int(np.nanargmin(np.where(z > 0, z, np.nan)))]
    print(f"glacier {g.area/1e6:.1f} km2, front {np.nanmin(np.where(z>0,z,np.nan)):.0f} m at {round(lo.x)},{round(lo.y)}, "
          f"{lo.distance(r3)/1000:.1f} km from R3")
front = Point(483675, 6837643)
near = fl[fl.distance(front) < 1500].copy(); near["d"] = near.distance(front)
cur = near.sort_values("d").iloc[0]
print("nearest 3DHP line", round(cur.d), "m away:", cur.gnis_name, cur.featuretypelabel)
path, names = [cur.geometry], [cur.gnis_name]
r3buf = r3.buffer(20)
for _ in range(400):
    if cur.geometry.intersects(r3buf):
        break
    dn = fl[fl.hydrosequence == cur.dnhydrosequence]
    if dn.empty:
        print("path ends"); break
    cur = dn.iloc[0]; path.append(cur.geometry); names.append(cur.gnis_name)
from shapely.ops import linemerge, unary_union
L = linemerge(unary_union(path))
print("path to R3", round(L.length), "m;", [n for i, n in enumerate(names) if n and n not in names[:i]])
nhd = gpd.read_file(f"{p}/shapefiles/nhd.gpkg", layer="flowlines").to_crs(crs).geometry.buffer(10).union_all()
print("on NHD", round(L.intersection(nhd).length), "m; meets R3 at", [round(v) for v in L.intersection(r3buf).centroid.coords[0]])
import pandas as pd
rgi = gpd.read_file(os.path.join(HERE, "data/domain_Matanuska/shapefiles/glaciers")) if os.path.isdir(os.path.join(HERE, "data/domain_Matanuska/shapefiles/glaciers")) else None
