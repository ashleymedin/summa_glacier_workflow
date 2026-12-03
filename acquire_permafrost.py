#!/usr/bin/env python3
"""ESA CCI Permafrost v5 (CryoGrid driven by MODIS LST, 0.01 deg, annual 1997-2023) over a domain, and its means per upland HRU.

Writes <domain>/attributes/permafrost/esacci_permafrost.nc, the cells over the domain's hru_id raster for each year:
  GST, T1m, T2m, T5m, T10m   mean annual ground temperature at the surface and at 1, 2, 5 and 10 m, degC
  ALT                        active layer thickness, m (missing where there is no permafrost)
  PFR                        permafrost fraction of the cell, %
read straight from CEDA by byte range (no login, about 2 MB a variable a year; files already written are reused unless
--refresh). In Alaska it adds the ground-ice class of the upper 5 m of permafrost, the permafrost extent and the soil texture of
Jorgenson et al. (2008), data/external/Jorgenson2008_permafrost. Writes the multi-year means over every HRU's upland
(domain_type 1) cells to <domain>/attributes/permafrost/hru_permafrost.csv, which soil_permafrost.py reads:
  cover       share of the HRU's upland cells ESA CCI covers (it leaves out some rock and ice)
  PFR, ALT, n_alt, GST..T10m   over the covered cells; ALT over the years with permafrost, n_alt of them
  ice, extent, texture          Jorgenson's class over the most of the HRU's upland, ice_<class> each class's share

    ./acquire_permafrost.py data/domain_SlateCreek
    ./acquire_permafrost.py data/domain_Gulkana --years 2005 2023
"""

import argparse
import glob
import os
import time

import geopandas as gpd
import netCDF4 as nc4
import pandas as pd
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject

CEDA = "https://dap.ceda.ac.uk/neodc/esacci/permafrost/data/{dir}/L4/area4/pp/v05.0/northern_hemisphere/{y}/" \
       "ESACCI-PERMAFROST-L4-{tag}-MODISLST_CRYOGRID-AREA4_PP-{y}-fv05.0.nc#mode=bytes"
PRODUCTS = {"ground_temperature": ("GTD", ["GST", "T1m", "T2m", "T5m", "T10m"]),
            "active_layer_thickness": ("ALT", ["ALT"]), "permafrost_extent": ("PFR", ["PFR"])}
UPLAND = 1
JORGENSON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "external", "Jorgenson2008_permafrost",
                         "Permafrost_AK_2008_AlbAK83.shp")
ICE_CLASSES = ["High", "Moderate", "Low", "Variable", "Unfrozen", "Glacier"]


def jorgenson(hru, tt, tc, b):
    """Jorgenson et al. (2008) ICECLOWASS, PF_EXTENT and TEXTURE on the domain grid, or None outside Alaska."""
    g = gpd.read_file(JORGENSON).to_crs(tc).cx[b.left:b.right, b.bottom:b.top]
    if g.empty:
        return None
    out = {}
    for col in ("ICECLOWASS", "PF_EXTENT", "TEXTURE"):
        codes = sorted(g[col].dropna().unique())
        r = rasterize(((geom, i + 1) for geom, i in zip(g.geometry, g[col].map(codes.index))), out_shape=hru.shape,
                      transform=tt, fill=0, dtype="int16")
        out[col] = (r, codes)
    return out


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
    jor = jorgenson(hru, tt, tc, b)
    rows = []
    for h in sorted(np.unique(hru[(typ == UPLAND) & (hru > 0)])):
        m = (typ == UPLAND) & (hru == h)
        alt = on_hru["ALT"][:, m]
        n_alt = int(np.sum(np.any(np.isfinite(alt), axis=1)))
        row = {"hru": int(h), "cells": int(m.sum()), "cover": float(np.mean(np.isfinite(on_hru["T1m"][0][m]))),
               "PFR": np.nanmean(on_hru["PFR"][0][m]), "ALT": np.nanmean(alt) if n_alt else np.nan, "n_alt": n_alt}
        row.update({k: np.nanmean(on_hru[k][0][m]) for k in ("GST", "T1m", "T2m", "T5m", "T10m")})
        if jor:
            for col, key in (("ICECLOWASS", "ice"), ("PF_EXTENT", "extent"), ("TEXTURE", "texture")):
                r, codes = jor[col]
                vals = r[m][r[m] > 0]
                row[key] = codes[np.bincount(vals).argmax() - 1] if vals.size else ""
                if col == "ICECLOWASS":
                    row.update({f"ice_{c}": float(np.mean(r[m] == codes.index(c) + 1)) if c in codes else 0. for c in ICE_CLASSES})
        rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(out_dir, "hru_permafrost.csv"), index=False, float_format="%.3f")
    print(f"{name}, {span} mean over each HRU's upland cells -> {out_dir}/hru_permafrost.csv")
    with pd.option_context("display.width", 200, "display.max_columns", 30):
        print(df.round(2).to_string(index=False))

if __name__ == "__main__":
    main()
