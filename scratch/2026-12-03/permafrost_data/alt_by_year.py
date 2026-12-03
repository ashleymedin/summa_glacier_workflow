#!/usr/bin/env python3
"""ESA CCI permafrost by year over each domain's upland: permafrost fraction (%), active layer (m, cells with permafrost), T2m (degC)."""
import glob, os, sys
import netCDF4 as nc, numpy as np, rasterio
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject
WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
for b in sys.argv[1:] or ["SlateCreek", "Gulkana", "Wolverine", "LemonCreek"]:
    d = f"{WF}/data/domain_{b}"
    with rasterio.open(glob.glob(f"{d}/attributes/glaciers/*_hru_id.tif")[0]) as r:
        hru, tt, tc = r.read(1), r.transform, r.crs
    with rasterio.open(glob.glob(f"{d}/attributes/glaciers/*_domain_type.tif")[0]) as r:
        up = (r.read(1) == 1) & (hru > 0)
    with nc.Dataset(f"{d}/attributes/permafrost/esacci_permafrost.nc") as f:
        lat, lon, yrs = f["lat"][:], f["lon"][:], f["year"][:]
        st = from_origin(lon[0] - .005, lat[-1] + .005, .01, .01)
        print(f"== {b}: upland {up.sum()} cells")
        for i, y in enumerate(yrs):
            v = {}
            for k in ("PFR", "ALT", "T2m"):
                g = np.full(hru.shape, np.nan, "f4")
                reproject(f[k][i].filled(np.nan)[::-1].astype("f4"), g, src_transform=st, src_crs="EPSG:4326", dst_transform=tt,
                          dst_crs=tc, src_nodata=np.nan, dst_nodata=np.nan, resampling=Resampling.nearest)
                v[k] = g[up]
            alt = v["ALT"][np.isfinite(v["ALT"])]
            print(f"  {y}: PFR {np.nanmean(v['PFR']):5.1f}%  permafrost cells {np.mean(v['PFR'] > 0):.2f}  "
                  f"ALT {np.mean(alt) if alt.size else np.nan:.2f} m  T2m {np.nanmean(v['T2m']):.2f} C")
