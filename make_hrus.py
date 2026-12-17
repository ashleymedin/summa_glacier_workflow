#!/usr/bin/env python3
"""Build a domain's GRU and HRUs from its basin: elevation bands of the setup's start surface, cut to the basin outline.

The GRU is the basin of glacier_extend.py (shapefiles/river_basins), whole glaciers included, or, where split_grus.py wrote
shapefiles/catchment/<name>_GRUs.shp, each of those GRUs, numbered as there. The HRUs are each GRU's elevation bands, the
YAML's hru_bands (edges in m, so n edges make n+1 HRUs), else bands hru_band_size (m, default 400) wide from the lowest elevation in
the basin, as SYMFLUENCE's ELEVATION_BAND_SIZE did, numbered up from the lowest, each the union of the basin cells of the start surface (domain_<name>_glacier_elv.tif: MERIT, with the USGS survey surface on the benchmark glacier in the added-data setup, so the setups' HRUs differ) in the band, so a band can be several islands.
With hru_valley: {hand: m, alpine: m} the classes are instead the valley floor (height above the nearest NHD stream, HAND, at most
`hand`), the upland above it, both below `alpine`, and the alpine above `alpine`, cut by any hru_bands edges above it: a split for dissected uplands, where a band edge
follows a contour up every side valley; its keep_bands lists GRUs that keep the bands (elevClass 10 + band). With hru_min_km2 a smaller band of a GRU joins its larger neighbour. A 3x3 median filter on the band numbers takes the single-cell speckle out. Writes

  shapefiles/catchment/<name>_HRUs_elevation.shp   GRU_ID, HRU_ID, elevClass, with HRU_area, centre and elev_mean (hru_attributes.py
                                                   writes the true values)
  shapefiles/catchment/<name>_HRUs_GRUs.shp        the GRU, as the HRUs dissolved

hru_attributes.py then fills settings/SUMMA/attributes.nc, which needs as many HRUs as it already holds.

    ./make_hrus.py domains/wolverine.yaml
"""

import argparse
import glob
import os

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.features import geometry_mask, shapes
from scipy.ndimage import median_filter
from shapely.geometry import shape
from shapely.ops import unary_union

from domain_config import load_config


def height_above_stream(project, name, c):
    """HAND (m) of each cell of the start surface's grid: its height above the NHD stream cell its water reaches, of the streams draining
    at least hru_valley stream_km2 (default 5 km2), on the surface with the flowlines lowered by burn_streams (default 20 m) so the
    drainage follows NHD."""
    from pysheds.grid import Grid
    path = os.path.join(project, "attributes", "elevation", "dem", f"domain_{name}_glacier_elv.tif")
    grid = Grid.from_raster(path)
    dem = grid.read_raster(path)
    with rasterio.open(path) as src:
        crs, shape_ = src.crs, src.shape
    flow = gpd.read_file(os.path.join(project, "shapefiles", "nhd.gpkg"), layer="flowlines").to_crs(crs)
    from rasterio.features import rasterize
    stream = rasterize([(g, 1) for g in flow.geometry], out_shape=shape_, transform=grid.affine, all_touched=True).astype(bool)
    z = dem.copy()
    z[stream] -= float(c.get("burn_streams", 20.0))
    fdir = grid.flowdir(grid.resolve_flats(grid.fill_depressions(grid.fill_pits(z))))
    acc, F, z0 = np.asarray(grid.accumulation(fdir)), np.asarray(fdir), np.asarray(dem, float)
    lat = grid.affine.f + grid.affine.e * (np.arange(z0.shape[0]) + 0.5)
    cell_km2 = abs(grid.affine.a * grid.affine.e) * 111.32 * 110.574 * np.cos(np.radians(lat))[:, None]
    stream &= acc * cell_km2 >= c["hru_valley"].get("stream_km2", 5.0)  # the valleys of streams draining this much, not every gully
    step = {64: (-1, 0), 128: (-1, 1), 1: (0, 1), 2: (1, 1), 4: (1, 0), 8: (1, -1), 16: (0, -1), 32: (-1, -1)}
    base = np.full(z0.shape, np.nan)  # elevation of the stream cell each cell drains to; downstream cells come first
    for flat in np.argsort(acc, axis=None)[::-1]:
        i, j = divmod(int(flat), z0.shape[1])
        if stream[i, j]:
            base[i, j] = z0[i, j]
        elif int(F[i, j]) in step:
            di, dj = step[int(F[i, j])]
            if 0 <= i + di < z0.shape[0] and 0 <= j + dj < z0.shape[1]:
                base[i, j] = base[i + di, j + dj]
    hand = z0 - base
    hand[~np.isfinite(hand)] = np.inf
    return hand


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("config", help="domain YAML in domains/")
    a = p.parse_args()
    c = load_config(a.config)
    project, name = c["project_dir"], c["domain"]
    basin = gpd.read_file(glob.glob(os.path.join(project, "shapefiles", "river_basins", "*.shp"))[0]).to_crs(4326)
    with rasterio.open(os.path.join(project, "attributes", "elevation", "dem", f"domain_{name}_glacier_elv.tif")) as src:
        dem, transform = src.read(1).astype(float), src.transform
        dem[dem == src.nodata] = np.nan
    inside = geometry_mask(list(basin.geometry), transform=transform, invert=True, out_shape=dem.shape) & np.isfinite(dem)
    edges = c.get("hru_bands")
    if not edges:
        lo, hi = np.nanmin(dem[inside]), np.nanmax(dem[inside])
        edges = list(np.arange(lo + c.get("hru_band_size", 400.0), hi, c.get("hru_band_size", 400.0)))
    band = np.where(inside, np.digitize(dem, edges) + 1, 0).astype(np.int16)
    keep_bands = []
    if c.get("hru_valley"):
        v = c["hru_valley"]
        keep_bands = v.get("keep_bands", [])  # GRUs that keep the elevation bands, as class 10 + band
        floor = height_above_stream(project, name, c) <= v["hand"]
        above = [e for e in edges if e > v["alpine"]]  # band edges above the alpine line still split it
        valley = np.where(inside, np.where(dem >= v["alpine"], 3 + np.digitize(dem, above), np.where(floor, 1, 2)), 0).astype(np.int16)
        valley = np.where(inside & (median_filter(valley, size=3) > 0), median_filter(valley, size=3), valley)
    smooth = median_filter(band, size=3)
    band = np.where(inside & (smooth > 0), smooth, band)
    split = os.path.join(project, "shapefiles", "catchment", f"{name}_GRUs.shp")
    grus = gpd.read_file(split).to_crs(4326) if os.path.exists(split) else gpd.GeoDataFrame({"GRU_ID": [1], "to_GRU": [0]}, geometry=[basin.union_all()], crs=4326)
    rows, cells = [], []
    nclass = max(len(edges) + 1, 3 + len([e for e in edges if c.get("hru_valley") and e > c["hru_valley"]["alpine"]]))
    for gru in grus.itertuples():
        in_gru = geometry_mask([gru.geometry], transform=transform, invert=True, out_shape=dem.shape) & (band > 0)
        bands = band.copy()
        if c.get("hru_valley") and int(gru.GRU_ID) not in keep_bands:
            bands = valley.copy()
        if c.get("hru_min_km2"):  # a band smaller than this in the GRU joins its larger neighbouring band
            lat = transform.f + transform.e * (np.arange(dem.shape[0]) + 0.5)
            cell = abs(transform.a * transform.e) * 111320.0 * 110574.0 * np.cos(np.radians(lat))[:, None] / 1e6 * np.ones(dem.shape)
            size = {k: cell[in_gru & (bands == k)].sum() for k in range(1, nclass + 1)}
            for k, s in size.items():
                if 0 < s < c["hru_min_km2"]:
                    bands[in_gru & (bands == k)] = max((n for n in (k - 1, k + 1) if n in size), key=lambda n: size[n])
        for k in range(1, nclass + 1):
            sel = in_gru & (bands == k)
            polys = [shape(g) for g, v in shapes(bands, mask=sel, transform=transform) if v == k]
            if polys:
                cls = k + 10 if c.get("hru_valley") and int(gru.GRU_ID) in keep_bands else k
                rows.append({"GRU_ID": int(gru.GRU_ID), "HRU_ID": len(rows) + 1, "elevClass": cls, "geometry": unary_union(polys)})
                cells.append(sel)
    hrus = gpd.GeoDataFrame(rows, crs=4326)
    utm = hrus.to_crs(c["utm_crs"])
    hrus["HRU_area"] = utm.geometry.area.values
    centre = utm.geometry.centroid.to_crs(4326)
    hrus["center_lon"], hrus["center_lat"] = centre.x.values, centre.y.values
    hrus["elev_mean"] = [float(np.nanmean(dem[sel])) for sel in cells]
    out = os.path.join(project, "shapefiles", "catchment")
    os.makedirs(out, exist_ok=True)
    hrus.to_file(os.path.join(out, f"{name}_HRUs_elevation.shp"))
    whole = hrus.dissolve(by="GRU_ID").reset_index()
    whole["gru_to_seg"], whole["HRU_ID"], whole["hru_type"] = whole["GRU_ID"], 1, "GRU"  # each GRU's own reach, its id
    whole["GRU_area"] = whole.to_crs(c["utm_crs"]).geometry.area.values
    whole[["GRU_ID", "gru_to_seg", "GRU_area", "HRU_ID", "hru_type", "elev_mean", "center_lon", "center_lat", "HRU_area", "geometry"]].to_file(
        os.path.join(out, f"{name}_HRUs_GRUs.shp"))
    print(f"{len(hrus)} HRUs in {len(grus)} GRU(s) from " + (f"valley floor, upland and alpine {c['hru_valley']}" if c.get("hru_valley") else f"the bands {[round(e) for e in edges]} m") + ": "
          + ", ".join(f"{r.HRU_ID} (GRU {r.GRU_ID}): {r.HRU_area / 1e6:.2f} km2 at {r.elev_mean:.0f} m" for r in hrus.itertuples()))


if __name__ == "__main__":
    main()
