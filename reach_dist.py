#!/usr/bin/env python3
"""Write a reachDist grid into a case's attributes.nc: for each glacier-grid cell the reach path crosses, the mean distance of
the path inside it from the reach's outlet (m), 0 elsewhere, so SUMMA's reach runs up to the lowest of them that holds ice.

The path is the domain's nhd.gpkg `reach` layer (nhd_reach.py), drawn from the recent ice front to the gauge.

    ./reach_dist.py ATTRIBUTES DOMAIN_YAML [--step 2]
"""

import argparse
import os
import sys

import geopandas as gpd
import netCDF4 as nc4
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from domain_config import load_config  # noqa: E402
from glacier_cold_state import grid_transforms  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("attributes")
    ap.add_argument("domain")
    ap.add_argument("--step", type=float, default=2.0, help="spacing of the points sampled along the path (m)")
    a = ap.parse_args()
    c = load_config(a.domain)
    tr, crs = grid_transforms(c["project_dir"], c["domain"], c["utm_epsg"])
    path = gpd.read_file(os.path.join(c["project_dir"], "shapefiles", "nhd.gpkg"), layer="reach").to_crs(crs).geometry.iloc[0]
    d = np.arange(0.0, path.length, a.step)
    pts = [path.interpolate(path.length - s) for s in d]  # the layer runs from the front to the gauge; d is from the gauge
    xy = np.array([(p.x, p.y) for p in pts])
    with nc4.Dataset(a.attributes, "a") as at:
        if "reachDist" not in at.variables:
            at.createVariable("reachDist", "f8", at["bed_elev"].dimensions, fill_value=0.0)
            at["reachDist"].long_name = "distance of a reach cell from the reach outlet, 0 off the reach"
            at["reachDist"].units = "m"
        out = np.zeros(at["bed_elev"].shape)
        for u in range(at.dimensions["gru"].size):
            for g in range(at.dimensions["grid"].size):
                gid, ny, nx = int(at["gridId"][g, u]), int(at["ny"][g, u]), int(at["nx"][g, u])
                if gid <= 0:
                    continue
                bed = np.ma.filled(at["bed_elev"][:ny, :nx, g, u].astype(float), np.nan)
                col, row = (~tr[gid]) * (xy[:, 0], xy[:, 1])
                i, j = np.floor(col).astype(int), np.floor(row).astype(int)
                on = (i >= 0) & (i < nx) & (j >= 0) & (j < ny)
                on[on] &= np.isfinite(bed[j[on], i[on]])
                if not on.any():
                    continue
                total, count = np.zeros((ny, nx)), np.zeros((ny, nx))
                np.add.at(total, (j[on], i[on]), d[on])
                np.add.at(count, (j[on], i[on]), 1)
                cells = count > 0
                out[:ny, :nx, g, u] = np.where(cells, total / np.maximum(count, 1), 0.0)
                print(f"grid {gid}: {cells.sum()} reach cells, {d[on].min():.0f}-{d[on].max():.0f} m from the outlet of {path.length:.0f} m")
        if not out.any():
            raise SystemExit(f"{a.attributes}: the reach crosses no glacier-grid cell with a bed")
        at["reachDist"][:] = out


if __name__ == "__main__":
    main()
