#!/usr/bin/env python3
"""Mean depth of Lemon Creek's three Thomas Glacier lakes, which have no bathymetry, two ways:
- the shore slope carried under the water (Hollister et al. 2011): depth at a point is the median slope of the land within
  `ring` m of the shore times its distance from the shore; Copernicus GLO-30 resampled to 10 m in UTM;
- the area-depth relation of glacial lakes, mean depth 0.104 A^0.42 (m, A in m2; Huggel et al. 2002).

    python scratch/2026-12-02/lake_depth/lake_depth.py
"""
import glob
import os
import sys

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.merge import merge
from rasterio.warp import Resampling, reproject
from scipy.ndimage import distance_transform_edt

HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, HERE)
from add_stream_grus import yaml_lakes  # noqa: E402
from domain_config import load_config  # noqa: E402
from glacier_cold_state import grid_transforms  # noqa: E402
import plot_glacier_end as pge  # noqa: E402

LAKES = {"upper lake": 91500, "Lake Thomas": 76200, "lower lake": 45000}
RES = 10.0

c = load_config(pge.cfg("lemon_creek_grus")) if hasattr(pge, "cfg") else load_config(os.path.join(HERE, "domains", "lemon_creek_grus.yaml"))
_, crs = grid_transforms(c["project_dir"], c["domain"], c["utm_epsg"])
c["utm_crs"] = crs
nhd = gpd.read_file(os.path.join(c["project_dir"], "shapefiles", "nhd.gpkg"), layer="waterbodies").to_crs(crs)
outlines = list(yaml_lakes(c).to_crs(crs).geometry) + list(nhd[nhd.FTYPE.isin([390, 436])].geometry)
srcs = [rasterio.open(f) for f in glob.glob(os.path.join(HERE, "data/external/Copernicus_GLO30/*N58_00_W13[45]*.tif"))]
mosaic, mtf = merge(srcs)
print(f"{'lake':12s} {'area':>7s} {'ring':>5s} {'slope':>6s} {'maxdist':>7s} {'max z':>6s} {'mean z':>6s} {'Huggel':>6s}")
for name, area in LAKES.items():
    g = min(outlines, key=lambda o: abs(o.area - area))
    x0, y0, x1, y1 = g.buffer(400).bounds
    nx, ny = int((x1 - x0) / RES), int((y1 - y0) / RES)
    tf = rasterio.transform.from_origin(x0, y1, RES, RES)
    z = np.full((ny, nx), np.nan)
    reproject(mosaic[0].astype(float), z, src_transform=mtf, src_crs=srcs[0].crs, dst_transform=tf, dst_crs=crs, resampling=Resampling.bilinear)
    gy, gx = np.gradient(z, RES)
    slope = np.hypot(gx, gy)
    inside = rasterize([(g, 1)], out_shape=z.shape, transform=tf).astype(bool)
    dist_in = distance_transform_edt(inside) * RES
    dist_out = distance_transform_edt(~inside) * RES
    for ring in (50, 100, 200):
        s = np.nanmedian(slope[(dist_out > 0) & (dist_out <= ring)])
        print(f"{name:12s} {g.area:7.0f} {ring:5d} {s:6.2f} {dist_in.max():7.0f} {s * dist_in.max():6.1f} {s * dist_in[inside].mean():6.1f} {0.104 * g.area ** 0.42:6.1f}")
    print(f"{'':12s} water surface spread in the DEM (std, m): {np.nanstd(z[inside & (dist_in > 20)]):.1f}")
