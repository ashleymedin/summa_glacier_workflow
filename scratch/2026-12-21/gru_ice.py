#!/usr/bin/env python3
"""Each GRU of a domain YAML: its largest starting glacier, and whether the GRU's named NHD stream (and from_ice) reaches it."""
import os, sys
import geopandas as gpd
HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, HERE)
from add_stream_grus import gru_line, start_ice
from domain_config import load_config
c = load_config(sys.argv[1]); crs = c["utm_crs"]; p = c["project_dir"]
grus = gpd.read_file(f"{p}/shapefiles/catchment/{c['domain']}_GRUs.shp").to_crs(crs).set_index("GRU_ID")
ice = start_ice(c)
for k, g in enumerate(c["grus"], start=1):
    gi = ice.intersection(grus.loc[k].geometry)
    polys = sorted(getattr(gi, "geoms", [gi]), key=lambda q: -q.area)
    line = gru_line(c, k)
    big = polys[0] if polys and not gi.is_empty else None
    print(f"G{k} {g['name']}: ice {gi.area/1e6:.1f} km2 in {len(polys)}, largest {big.area/1e6 if big else 0:.1f} km2; "
          f"reach touches largest {bool(big) and line.distance(big) < 50}, any ice {line.distance(gi) < 50 if not gi.is_empty else False}")
