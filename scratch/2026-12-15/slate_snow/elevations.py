#!/usr/bin/env python3
"""Slate snow targets: SWEML cells' elevations and basin weights against the HRUs', and the HRU nearest SNOTEL 958."""
import glob, os, sys
import numpy as np, xarray as xr, rasterio
from rasterio.merge import merge
from rasterio.mask import mask
from shapely.geometry import box, mapping
sys.path.insert(0, os.getcwd())
import sweml_swe
from domain_config import load_config

c = load_config("domains/slate_creek.yaml")
with xr.open_dataset(sorted(glob.glob("data/external/SWEML/SWEML_AKCA_*.nc"))[0]) as d:
    lat, lon = d.lat.values, d.lon.values
w = sweml_swe.basin_weights(c, lat, lon)
tiles = [rasterio.open(f) for f in glob.glob("data/external/Copernicus_GLO30/*N6[67]*W15[01]*DEM.tif")]
print("tiles", [os.path.basename(t.name) for t in tiles])
dem, tr = merge(tiles)
from rasterio.io import MemoryFile
with MemoryFile() as m:
    with m.open(driver="GTiff", height=dem.shape[1], width=dem.shape[2], count=1, dtype=dem.dtype, crs=tiles[0].crs, transform=tr) as r:
        r.write(dem)
        for i, j in np.argwhere(w > 0):
            b = box(lon[j] - .125, lat[i] - .125, lon[j] + .125, lat[i] + .125)
            try:
                a, _ = mask(r, [mapping(b)], crop=True, nodata=-9999)
                a = a[a > -1000]
                print(f"cell ({lat[i]:.3f},{lon[j]:.3f}) weight {w[i,j]:.2f}: mean {a.mean():.0f} m, p10-p90 {np.percentile(a,10):.0f}-{np.percentile(a,90):.0f}, coverage {a.size/ (r.res[0]**-2*0.0625):.2f}")
            except ValueError as e:
                print("cell outside tiles", lat[i], lon[j], e)
at = xr.open_dataset("runs/slate_general_stream/summa_inputs/attributes.nc")
el, ar = at.elevation.values, at.HRUarea.values
print("basin HRU mean elevation (area-weighted)", round(float((el * ar).sum() / ar.sum())))
for k in range(len(el)):
    print(f"HRU {k+1} (hruId {int(at.hruId[k])}) elev {el[k]:.0f} m area {ar[k]/1e6:.1f} km2 veg {int(at.vegTypeIndex[k])}")
