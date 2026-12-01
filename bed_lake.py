#!/usr/bin/env python3
"""A proglacial lake from the glacier bed: the closed basin of a case's glacier-grid bed that the reach path crosses, once
the path is carved into the bed at the elevations of a finer DEM (a 64 m grid does not resolve a gorge, so without this the
valley holds water up to its walls). The lake is the basin filled to its sill, the lowest point of the carved path below it.

Prints the wetland keys of cases.yaml it gives (max_area, elevation = the sill, outlet_depth = the mean depth filled to it,
shape = the exponent of stage against area below it) and, with --write, writes the basin's cells as wetlandMask into the
attributes (the HRU each cell belongs to is the attributes' cell2hruId; --hru keeps only that HRU's).

--under-ice keeps only basins the glacier of the coldState.nc beside the attributes covers at the start: a lake already open is a
flat water surface in the DEM, not a basin. --gru K takes only GRU K's reach.

    ./bed_lake.py ATTRIBUTES DOMAIN_YAML [--dem DEM.tif ...] [--min-depth 0.5] [--write] [--hru ID] [--gru K] [--under-ice] [--json]
"""

import argparse
import glob
import json
import os
import sys

import geopandas as gpd
import netCDF4 as nc4
import numpy as np
import rasterio
from pyproj import Transformer
from scipy.ndimage import label
from skimage.morphology import reconstruction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from domain_config import load_config  # noqa: E402
from compare_glacier_change import THICK4AREA  # noqa: E402
from glacier_cold_state import grid_transforms  # noqa: E402


def sample(dems, lon, lat):
    """Elevation of each point from the first DEM that covers it (NaN where none does)."""
    z = np.full(len(lon), np.nan)
    for path in dems:
        with rasterio.open(path) as r:
            x, y = Transformer.from_crs(4326, r.crs, always_xy=True).transform(lon, lat)
            b = r.bounds
            inside = np.isnan(z) & (x >= b.left) & (x < b.right) & (y > b.bottom) & (y <= b.top)
            if inside.any():
                v = np.array([s[0] for s in r.sample(zip(x[inside], y[inside]))], float)
                v[v == r.nodata] = np.nan
                z[inside] = v
    return z


def shape_exponent(bed, cells, sill):
    """wetlandShape: the power of area that stage above the floor follows below the sill, fitted over the basin's hypsometry."""
    z = np.sort(bed[cells])
    levels = np.linspace(z[0], sill, 30)[1:]
    area = np.array([(z < h).sum() for h in levels], float) / z.size
    stage = (levels - z[0]) / (sill - z[0])
    ok = (area > 0.05) & (area < 1)
    return float(np.polyfit(np.log(area[ok]), np.log(stage[ok]), 1)[0]) if ok.sum() > 3 else 1.0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("attributes")
    ap.add_argument("domain")
    ap.add_argument("--dem", nargs="+", help="finer DEMs to carve the path with (default the Copernicus GLO-30 tiles in data/external)")
    ap.add_argument("--min-depth", type=float, default=0.5, help="shallowest water that counts as lake (m)")
    ap.add_argument("--step", type=float, default=5.0, help="spacing of the points sampled along the path (m)")
    ap.add_argument("--write", action="store_true", help="write the basin into the attributes as wetlandMask")
    ap.add_argument("--hru", type=int, help="hruId whose cells the mask keeps")
    ap.add_argument("--json", action="store_true", help="print the wetland keys as one JSON line instead")
    ap.add_argument("--gru", type=int, help="only this GRU's reach (1-based)")
    ap.add_argument("--under-ice", action="store_true", help="only basins under the starting glacier of coldState.nc")
    a = ap.parse_args()
    c = load_config(a.domain)
    dems = a.dem or sorted(glob.glob(os.path.join(HERE, "data", "external", "Copernicus_GLO30", "*.tif")))
    tr, crs = grid_transforms(c["project_dir"], c["domain"], c["utm_epsg"])
    if c.get("grus"):  # one reach per GRU (add_stream_grus.py)
        from add_stream_grus import gru_line
        c["utm_crs"] = crs
        paths = [(f"GRU {k} reach", gru_line(c, k)) for k in range(1, len(c["grus"]) + 1) if a.gru in (None, k)]
    else:
        paths = [("reach", gpd.read_file(os.path.join(c["project_dir"], "shapefiles", "nhd.gpkg"), layer="reach").to_crs(crs).geometry.iloc[0])]

    ice = None
    if a.under_ice:
        with nc4.Dataset(os.path.join(os.path.dirname(os.path.abspath(a.attributes)), "coldState.nc")) as cs:
            ice = np.ma.filled(cs["surface_elev"][:].astype(float), np.nan)
    with nc4.Dataset(a.attributes, "a" if a.write else "r") as at:
        if ice is not None:
            ice = (ice - np.ma.filled(at["bed_elev"][:].astype(float), np.nan)) > THICK4AREA
        mask = np.zeros(at["bed_elev"].shape)
        found = []  # (name, cell centres, cell size) of each basin kept
        for name, path in paths:
            xy = np.array([path.interpolate(s).coords[0] for s in np.arange(0.0, path.length, a.step)])
            lon, lat = Transformer.from_crs(crs, 4326, always_xy=True).transform(xy[:, 0], xy[:, 1])
            best = find_basin(at, tr, xy, sample(dems, np.asarray(lon), np.asarray(lat)), a.min_depth, ice)
            if best is None:
                print(f"{name}: no closed basin")
                continue
            _, g, u, cells, sill, bed, depth, cell = best
            jj, ii = np.nonzero(cells)
            centres = np.column_stack(tr[int(at["gridId"][g, u])] * (ii + 0.5, jj + 0.5))
            same = next((n for n, c0, s0 in found if (np.hypot(*(centres[:, None] - c0[None]).transpose(2, 0, 1)).min(axis=1) < s0).mean() > 0.5), None)
            if same:  # another reach crossed it first, on its own grid
                print(f"{name}: the lake of {same}")
                continue
            found.append((name, centres, np.sqrt(cell)))
            if a.hru is not None:
                cells = cells & (np.ma.filled(at["cell2hruId"][:cells.shape[0], :cells.shape[1], g, u], -1) == a.hru)
            area = cells.sum() * cell
            mean_depth = float(depth[cells].mean())
            shape = shape_exponent(bed, cells, sill)
            if a.json:
                print(json.dumps({"max_area": round(float(area)), "elevation": round(float(sill), 1), "outlet_depth": round(mean_depth, 2), "shape": round(shape, 2)}))
            else:
                print(f"{name}: {cells.sum()} cells, max_area {area:.0f} m2, elevation (sill) {sill:.1f} m, outlet_depth (mean) {mean_depth:.2f} m, "
                      f"deepest {depth[cells].max():.1f} m, volume {mean_depth * area / 1e6:.3f} hm3, shape {shape:.2f}")
            mask[:cells.shape[0], :cells.shape[1], g, u] = np.maximum(mask[:cells.shape[0], :cells.shape[1], g, u], cells)
        if a.write:
            if not mask.any():
                raise SystemExit("no closed basin on any reach")
            if "wetlandMask" not in at.variables:
                at.createVariable("wetlandMask", "f8", at["bed_elev"].dimensions, fill_value=0.0)
                at["wetlandMask"].long_name = "binary mask of cells a wetland can fill once free of ice"
            at["wetlandMask"][:] = np.maximum(np.ma.filled(at["wetlandMask"][:], 0.0), mask)  # another lake's cells stay


def find_basin(at, tr, xy, zpath, min_depth, ice=None):
    """The deepest-by-volume basin a path crosses on any glacier grid, of those under ice at the start if ice (ygrid, xgrid,
    grid, gru) is given: (volume, grid, gru, cells, sill, bed, depth, cell area)."""
    best = None
    for u in range(at.dimensions["gru"].size):
        for g in range(at.dimensions["grid"].size):
            gid, ny, nx = int(at["gridId"][g, u]), int(at["ny"][g, u]), int(at["nx"][g, u])
            if gid <= 0:
                continue
            bed = np.ma.filled(at["bed_elev"][:ny, :nx, g, u].astype(float), np.nan)
            col, row = (~tr[gid]) * (xy[:, 0], xy[:, 1])
            i, j = np.floor(col).astype(int), np.floor(row).astype(int)
            on = (i >= 0) & (i < nx) & (j >= 0) & (j < ny) & np.isfinite(zpath)
            if not on.any():
                continue
            valid = np.isfinite(bed)
            carved = np.where(valid, bed, -1e4)  # off the grid drains
            np.minimum.at(carved, (j[on], i[on]), zpath[on])
            seed = carved.copy()
            seed[1:-1, 1:-1] = carved.max()
            seed[~valid] = carved[~valid]
            filled = reconstruction(seed, carved, method="erosion")
            depth = np.where(valid, filled - carved, 0.0)
            basins, _ = label(depth >= min_depth)
            for k in np.unique(basins[j[on], i[on]]):
                if k == 0:
                    continue
                cells = basins == k
                if ice is not None and not (cells & ice[:ny, :nx, g, u]).any():
                    continue
                volume = depth[cells].sum()
                if best is None or volume > best[0]:
                    best = (volume, g, u, cells, filled[cells].max(), bed, depth, abs(tr[gid].a * tr[gid].e))
    return best


if __name__ == "__main__":
    main()
