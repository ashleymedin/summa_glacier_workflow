#!/usr/bin/env python3
"""The open water of one Sentinel-2 scene in a domain's lake box, by acquire_lake_area.py's test, as a GeoTIFF (1 water, 0 not, 255 bad).

    ./lake_mask.py DOMAIN_YAML SCENE_ID OUTPUT.tif [--box N]
"""
import argparse
import json
import os
import sys
import urllib.request

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.windows import from_bounds

W = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
sys.path.insert(0, W)
from acquire_lake_area import SCL_BAD, SOURCES  # noqa: E402
from domain_config import load_config  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("domain"); p.add_argument("scene"); p.add_argument("output"); p.add_argument("--box", type=int, default=0)
p.add_argument("--bounds", type=float, nargs=4, metavar=("W", "S", "E", "N"), help="a lon/lat box in place of the domain's")
p.add_argument("--ndwi", type=float, default=0.3); p.add_argument("--mndwi", type=float, default=0.6); p.add_argument("--max-blue", type=float, default=0.25)
a = p.parse_args()
box = a.bounds or load_config(a.domain)["observations"]["lake_area"][a.box]["box"]
src = SOURCES["sentinel2"]
with urllib.request.urlopen(f"{src['stac'].rsplit('/', 1)[0]}/collections/{src['collection']}/items/{a.scene}", timeout=120) as r:
    item = json.load(r)
h = bool(item["properties"].get("earthsearch:boa_offset_applied"))
bands, profile = {}, None
for k in ("green", "nir", "blue", "swir16", "scl"):
    asset = item["assets"][k]
    with rasterio.open(asset["href"]) as r:
        T = Transformer.from_crs(4326, r.crs, always_xy=True)
        (x0, x1), (y0, y1) = zip(T.transform(box[0], box[1]), T.transform(box[2], box[3]))
        w = from_bounds(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), r.transform)
        if profile is None:  # the green band's 10 m grid
            shape = (int(round(w.height)), int(round(w.width)))
            profile = dict(driver="GTiff", dtype="uint8", count=1, crs=r.crs, transform=r.window_transform(w), height=shape[0], width=shape[1], nodata=255)
        x = r.read(1, window=w, boundless=True, out_shape=shape).astype(float)
    rb = (asset.get("raster:bands") or [{}])[0]
    bands[k] = x if k == "scl" else x * rb.get("scale", 1.0) + (0.0 if h else rb.get("offset", 0.0))
G, N, B, S = bands["green"], bands["nir"], bands["blue"], bands["swir16"]
with np.errstate(divide="ignore", invalid="ignore"):
    water = ((G - N) / (G + N) > a.ndwi) & ((G - S) / (G + S) > a.mndwi) & (B < a.max_blue)
out = np.where(np.isin(bands["scl"], SCL_BAD), 255, water).astype("uint8")
with rasterio.open(a.output, "w", **profile) as d:
    d.write(out, 1)
print(f"{a.scene}: water {water.sum() * 1e-4:.4f} km2, bad {np.mean(out == 255):.3f}; wrote {a.output}")
