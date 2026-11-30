#!/usr/bin/env python3
"""Valley floor along each basin reach from Copernicus GLO-30 at 10 m: cells within 1 or 2 m of the reach (its profile made to
fall toward the gauge) joined to it, and the part beside stretches under 3% slope, the plain a fan or delta can spread over."""
import sys, os, glob
sys.path.insert(0, os.getcwd())
import numpy as np, geopandas as gpd, rasterio
from rasterio.warp import reproject, Resampling
from scipy.ndimage import label
from scipy.spatial import cKDTree
from domain_config import load_config
for dom in ["wolverine", "gulkana"]:
    c = load_config(f"domains/{dom}.yaml"); crs = f"EPSG:{c['utm_epsg']}"
    path = gpd.read_file(os.path.join(c["project_dir"], "shapefiles", "nhd.gpkg"), layer="reach").to_crs(crs).geometry.iloc[0]
    x0, y0, x1, y1 = path.buffer(600).bounds
    res = 10.0
    nx, ny = int((x1 - x0) / res), int((y1 - y0) / res)
    tr = rasterio.transform.from_origin(x0, y1, res, res)
    dem = np.full((ny, nx), np.nan)
    for f in glob.glob("data/external/Copernicus_GLO30/*.tif"):
        with rasterio.open(f) as r:
            tmp = np.full((ny, nx), np.nan)
            reproject(rasterio.band(r, 1), tmp, dst_transform=tr, dst_crs=crs, resampling=Resampling.bilinear, dst_nodata=np.nan)
            dem = np.where(np.isnan(dem), tmp, dem)
    s = np.arange(0, path.length, 10.0)
    pts = np.array([path.interpolate(path.length - d).coords[0] for d in s])  # from the gauge up
    col = ((pts[:, 0] - x0) / res).astype(int); row = ((y1 - pts[:, 1]) / res).astype(int)
    zp = dem[row, col]
    zp = np.minimum.accumulate(zp[::-1])[::-1]  # water runs down: the path never rises toward the gauge
    slope = np.gradient(zp, s)
    yy, xx = np.mgrid[0:ny, 0:nx]; X = x0 + (xx + 0.5) * res; Y = y1 - (yy + 0.5) * res
    d, k = cKDTree(pts).query(np.c_[X.ravel(), Y.ravel()])
    hand = (dem.ravel() - zp[k]).reshape(ny, nx)
    near = (d.reshape(ny, nx) < 400)
    for h in (1.0, 2.0):
        floor = near & (hand < h)
        lab, _ = label(floor); keep = np.isin(lab, np.unique(lab[row, col])) & floor
        flat = keep & (np.abs(slope[k].reshape(ny, nx)) < 0.03)
        print(f"{dom} hand<{h} m: valley floor on the path {keep.sum()*res*res/1e3:.0f}e3 m2, of it on stretches under 3% slope {flat.sum()*res*res/1e3:.0f}e3 m2")
    seg = np.abs(slope) < 0.03
    print(f"  path {path.length:.0f} m, under 3%: {seg.sum()*10:.0f} m; profile every 200 m: " + " ".join(f"{int(a)}:{b:.0f}" for a, b in zip(s[::20], zp[::20])))
