#!/usr/bin/env python3
"""wetlandFlatArea of a fan or delta from the valley floor: Copernicus GLO-30 at 10 m along the domain's reach, its profile made to
fall toward the gauge; the floor is the cells joined to the reach within h of its profile (height above the channel), beside
stretches under 3% slope. The area it gains per metre of h between 0.5 and 2 m is the spread above the outlet (m2 m-1); the water
at h near 0 (the lake, the threads) drops out of that slope.

    ./valley_floor.py DOMAIN_YAML [DOMAIN_YAML ...] [--json]
"""
import argparse
import json
import glob
import os
import sys

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.warp import Resampling, reproject
from scipy.ndimage import label
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from domain_config import load_config  # noqa: E402

RES, NEAR, FLAT = 10.0, 400.0, 0.03
H = np.arange(0.25, 3.01, 0.25)


def floor_area(domain):
    """Floor area within each h of H (m2), and the reach length under 3% slope (m)."""
    c = load_config(domain)
    crs = f"EPSG:{c['utm_epsg']}"
    path = gpd.read_file(os.path.join(c["project_dir"], "shapefiles", "nhd.gpkg"), layer="reach").to_crs(crs).geometry.iloc[0]
    x0, y0, x1, y1 = path.buffer(NEAR + 200).bounds
    nx, ny = int((x1 - x0) / RES), int((y1 - y0) / RES)
    tr = rasterio.transform.from_origin(x0, y1, RES, RES)
    dem = np.full((ny, nx), np.nan)
    for f in sorted(glob.glob(os.path.join(HERE, "data/external/Copernicus_GLO30/*.tif"))):
        with rasterio.open(f) as r:
            tmp = np.full((ny, nx), np.nan)
            reproject(rasterio.band(r, 1), tmp, dst_transform=tr, dst_crs=crs, resampling=Resampling.bilinear, dst_nodata=np.nan)
            dem = np.where(np.isnan(dem), tmp, dem)
    s = np.arange(0, path.length, RES)
    pts = np.array([path.interpolate(path.length - d).coords[0] for d in s])  # from the gauge up
    col, row = ((pts[:, 0] - x0) / RES).astype(int), ((y1 - pts[:, 1]) / RES).astype(int)
    zp = np.minimum.accumulate(dem[row, col][::-1])[::-1]  # the path never rises toward the gauge
    slope = np.gradient(zp, s)
    yy, xx = np.mgrid[0:ny, 0:nx]
    d, k = cKDTree(pts).query(np.c_[(x0 + (xx + 0.5) * RES).ravel(), (y1 - (yy + 0.5) * RES).ravel()])
    hand = (dem.ravel() - zp[k]).reshape(ny, nx)
    beside = (d.reshape(ny, nx) < NEAR) & (np.abs(slope[k]).reshape(ny, nx) < FLAT)
    area = []
    for h in H:
        lab, _ = label(beside & (hand < h))
        area.append(np.isin(lab, np.unique(lab[row, col])[1:]).sum() * RES * RES)
    return np.array(area), (np.abs(slope) < FLAT).sum() * RES


def flat_area(domain):
    """wetlandFlatArea (m2 m-1), the floor's area gained per metre of h from 0.5 to 2 m, with the floor area and flat length."""
    area, flat_len = floor_area(domain)
    fit = (H >= 0.5) & (H <= 2.0)
    return float(np.polyfit(H[fit], area[fit], 1)[0]), area, flat_len


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("domains", nargs="+")
    ap.add_argument("--json", action="store_true", help="print {flat_area} as one JSON line per domain")
    a = ap.parse_args()
    for domain in a.domains:
        F, area, flat_len = flat_area(domain)
        if a.json:
            print(json.dumps({"flat_area": round(F, -2)}))
            continue
        print(f"{domain}: {flat_len:.0f} m of reach under 3%; floor area by h (m): " + " ".join(f"{h:g}:{v / 1e3:.0f}e3" for h, v in zip(H, area)))
        print(f"  wetlandFlatArea {F:.0f} m2 m-1 (0.5-2 m)")


if __name__ == "__main__":
    main()
