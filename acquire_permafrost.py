#!/usr/bin/env python3
"""ESA CCI Permafrost v5 (CryoGrid driven by MODIS LST, 0.01 deg, annual 1997-2023) over a domain, and its means per upland HRU.

Writes <domain>/attributes/permafrost/esacci_permafrost.nc, the cells over the domain's hru_id raster for each year:
  GST, T1m, T2m, T5m, T10m   mean annual ground temperature at the surface and at 1, 2, 5 and 10 m, degC
  ALT                        active layer thickness, m (missing where there is no permafrost)
  PFR                        permafrost fraction of the cell, %
and prints the multi-year mean of each over every HRU's upland (domain_type 1) cells. Read straight from CEDA by byte
range (no login, about 2 MB a variable a year); files already written are reused unless --refresh.

    ./acquire_permafrost.py data/domain_SlateCreek
    ./acquire_permafrost.py data/domain_Gulkana --years 2005 2023
"""

import argparse
import glob
import os
import time

import netCDF4 as nc4
import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject

CEDA = "https://dap.ceda.ac.uk/neodc/esacci/permafrost/data/{dir}/L4/area4/pp/v05.0/northern_hemisphere/{y}/" \
       "ESACCI-PERMAFROST-L4-{tag}-MODISLST_CRYOGRID-AREA4_PP-{y}-fv05.0.nc#mode=bytes"
PRODUCTS = {"ground_temperature": ("GTD", ["GST", "T1m", "T2m", "T5m", "T10m"]),
            "active_layer_thickness": ("ALT", ["ALT"]), "permafrost_extent": ("PFR", ["PFR"])}
UPLAND = 1


def cut(years, box):
    """Each variable as (year, lat, lon) over box (west, south, east, north), with its lat and lon."""
    out, lat, lon = {}, None, None
    for d, (tag, names) in PRODUCTS.items():
        for name in names:
            out[name] = []
        for y in years:
            for attempt in range(5):  # CEDA's byte-range reads fail now and then
                try:
                    with nc4.Dataset(CEDA.format(dir=d, tag=tag, y=y)) as f:
                        la, lo = f["lat"][:], f["lon"][:]
                        j = np.flatnonzero((la >= box[1] - 0.01) & (la <= box[3] + 0.01))
                        i = np.flatnonzero((lo >= box[0] - 0.01) & (lo <= box[2] + 0.01))
                        cells = [np.ma.filled(f[n][0, j[0]:j[-1] + 1, i[0]:i[-1] + 1].astype("f4"), np.nan) for n in names]
                    break
                except (RuntimeError, OSError):
                    if attempt == 4:
                        raise
                    time.sleep(10)
            lat, lon = la[j], lo[i]
            for n, c in zip(names, cells):
                out[n].append(c)
            print(f"  {d} {y}")
    return {k: np.stack(v) for k, v in out.items()}, lat, lon


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("domain", help="a data/domain_<name> folder")
    p.add_argument("--years", type=int, nargs=2, default=[2005, 2011], metavar=("FIRST", "LAST"))
    p.add_argument("--refresh", action="store_true", help="fetch again over an existing file")
    a = p.parse_args()
    name = os.path.basename(os.path.normpath(a.domain)).replace("domain_", "")
    hru_tif = glob.glob(os.path.join(a.domain, "attributes", "glaciers", "*_hru_id.tif"))[0]
    typ_tif = hru_tif.replace("_hru_id.tif", "_domain_type.tif")
    with rasterio.open(hru_tif) as r:
        hru, tt, tc, b = r.read(1), r.transform, r.crs, r.bounds
    with rasterio.open(typ_tif) as r:
        typ = r.read(1)
    out_dir = os.path.join(a.domain, "attributes", "permafrost")
    path = os.path.join(out_dir, "esacci_permafrost.nc")
    years = list(range(a.years[0], a.years[1] + 1))
    if a.refresh or not os.path.exists(path):
        os.makedirs(out_dir, exist_ok=True)
        print(f"{name}: ESA CCI Permafrost v5, {years[0]}-{years[-1]}")
        data, lat, lon = cut(years, (b.left, b.bottom, b.right, b.top))
        with nc4.Dataset(path, "w") as f:
            f.source = "ESA CCI Permafrost v5.0 (Obu et al.), CEDA neodc/esacci/permafrost, area4 pp northern hemisphere"
            f.createDimension("year", len(years)), f.createDimension("lat", len(lat)), f.createDimension("lon", len(lon))
            f.createVariable("year", "i4", ("year",))[:] = years
            f.createVariable("lat", "f8", ("lat",))[:] = lat
            f.createVariable("lon", "f8", ("lon",))[:] = lon
            for k, v in data.items():
                var = f.createVariable(k, "f4", ("year", "lat", "lon"), zlib=True, fill_value=np.nan)
                var.units = {"ALT": "m", "PFR": "%"}.get(k, "degC")
                var[:] = v
    with nc4.Dataset(path) as f:
        lat, lon = f["lat"][:], f["lon"][:]
        data = {k: np.nanmean(f[k][:].filled(np.nan), axis=0) if k != "ALT" else f[k][:].filled(np.nan)
                for k in f.variables if k not in ("year", "lat", "lon")}
        span = f"{f['year'][0]}-{f['year'][-1]}"
    src_t = from_origin(lon[0] - 0.005, lat[-1] + 0.005, 0.01, 0.01)  # lat ascends in the file
    on_hru = {}
    for k, v in data.items():
        layers = v if v.ndim == 3 else v[None]
        acc = []
        for layer in layers:
            g = np.full(hru.shape, np.nan, "f4")
            reproject(layer[::-1].astype("f4"), g, src_transform=src_t, src_crs="EPSG:4326", dst_transform=tt, dst_crs=tc,
                      src_nodata=np.nan, dst_nodata=np.nan, resampling=Resampling.nearest)
            acc.append(g)
        on_hru[k] = np.stack(acc)
    print(f"{name}, {span} mean over each HRU's upland cells (ALT: mean of the years with permafrost, and in how many)")
    print("  HRU  cells  PFR(%)  ALT(m)  yrs   GST    T1m    T2m    T5m   T10m (degC)")
    for h in sorted(np.unique(hru[(typ == UPLAND) & (hru > 0)])):
        m = (typ == UPLAND) & (hru == h)
        alt = on_hru["ALT"][:, m]
        n_alt = int(np.sum(np.any(np.isfinite(alt), axis=1)))
        row = [np.nanmean(on_hru[k][0][m]) for k in ("PFR",)] + [np.nanmean(alt) if n_alt else np.nan]
        row += [np.nanmean(on_hru[k][0][m]) for k in ("GST", "T1m", "T2m", "T5m", "T10m")]
        print(f"  {h:3d} {m.sum():6d}  {row[0]:6.1f}  {row[1]:6.2f}  {n_alt:3d} " + " ".join(f"{x:6.2f}" for x in row[2:]))


if __name__ == "__main__":
    main()
