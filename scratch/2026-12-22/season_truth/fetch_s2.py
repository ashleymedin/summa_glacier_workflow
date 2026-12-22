#!/usr/bin/env python3
"""Every Sentinel-2 scene over a basin, as one stack (green, red, nir, swir16 reflectance x 10000, scl) and its cell size: fetch_s2.py <domain> <epsg> <out.npz> [cell m, 20]."""
import sys, os
from concurrent.futures import ThreadPoolExecutor
import geopandas as gpd, numpy as np, rasterio
from rasterio.windows import from_bounds
from rasterio.enums import Resampling
from rasterio.warp import transform_bounds, reproject
from rasterio.transform import from_origin
sys.path.insert(0, os.getcwd())
from acquire_lake_area import SOURCES, search
dom, epsg, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; c = int(sys.argv[4]) if len(sys.argv) > 4 else 20
name = dom.split("_")[0]; src = SOURCES["sentinel2"]
b = gpd.read_file(f"data/domain_{dom}/shapefiles/catchment/{name}_HRUs_elevation.shp").to_crs(epsg).buffer(200).total_bounds
x0, y0 = np.floor(b[0] / c) * c, np.floor(b[1] / c) * c; x1, y1 = np.ceil(b[2] / c) * c, np.ceil(b[3] / c) * c
shape = int((y1 - y0) / c), int((x1 - x0) / c); T = from_origin(x0, y1, c, c)
items = [i for i in search(src, transform_bounds(epsg, 4326, x0, y0, x1, y1), "2016-03-01", "2026-12-01", 85) if 3 <= int(i["properties"]["datetime"][5:7]) <= 11]
print(len(items), "scenes, grid", shape, flush=True)
def one(it):
    a = it["assets"]; r = []
    try:
        for k in ("green", "red", "nir", "swir16", "scl"):
            with rasterio.open(a[k]["href"]) as s:
                if s.crs.to_epsg() == epsg:
                    x = s.read(1, window=from_bounds(x0, y0, x1, y1, s.transform), boundless=True, out_shape=shape, resampling=Resampling.nearest if k == "scl" else Resampling.average)
                else:
                    w = transform_bounds(epsg, s.crs, x0 - 200, y0 - 200, x1 + 200, y1 + 200); W = from_bounds(*w, s.transform); z = s.read(1, window=W, boundless=True); x = np.zeros(shape, z.dtype)
                    reproject(z, x, src_transform=s.window_transform(W), src_crs=s.crs, dst_transform=T, dst_crs=f"EPSG:{epsg}", resampling=Resampling.nearest)
            if k != "scl":
                off = 0 if it["properties"].get("earthsearch:boa_offset_applied") else round((a[k].get("raster:bands") or [{}])[0].get("offset", 0) * 10000)
                x = np.where(x == 0, 0, np.clip(x.astype(int) + off, 1, 30000))
            r.append(x.astype("uint16"))
    except (rasterio.errors.RasterioIOError, KeyError) as e: print("skipped", it["id"], repr(e), flush=True); return None
    return None if (r[4] == 0).mean() > 0.8 else (it["properties"]["datetime"][:19], it["id"], np.stack(r))
with ThreadPoolExecutor(12) as p: R = [x for x in p.map(one, items) if x]
np.savez_compressed(out, date=[x[0] for x in R], id=[x[1] for x in R], x=np.stack([x[2] for x in R]), origin=[x0, y1], epsg=epsg, cell=c); print("kept", len(R))
