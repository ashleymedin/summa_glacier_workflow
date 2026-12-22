#!/usr/bin/env python3
"""Write a reachDist grid into a case's attributes.nc: for each glacier-grid cell the reach path crosses, the mean distance of
the path inside it from the reach's outlet (m), 0 elsewhere, so SUMMA's reach runs up to the lowest of them that holds ice. With --start the reach begins that far up the path from the gauge
(a fan below it), its distances measured from there.

The path is the domain's nhd.gpkg `reach` layer (nhd_reach.py), drawn from the recent ice front to the gauge, continued up the bed
under the ice by `reach_bed` when it is written (stream_path), so the reach can lengthen as the glacier leaves the bed and shorten as it advances. With --grus, each
GRU's own reach (add_stream_grus.py, its YAML `grus:` entry, water bodies kept), continued up its bed stem (reach_bed_gru<k>) when
written, in that GRU's grids only, from that reach's outlet.

    ./reach_dist.py ATTRIBUTES DOMAIN_YAML [--step 2] [--grus] [--start 0]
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
    ap.add_argument("--grus", action="store_true", help="a reach per GRU of a split domain (stream: grus)")
    ap.add_argument("--start", type=float, default=0.0, help="distance up the path from the gauge where the reach begins (m)")
    a = ap.parse_args()
    c = load_config(a.domain)
    tr, crs = grid_transforms(c["project_dir"], c["domain"], c["utm_epsg"])

    def sample(path):
        """Points every --step m along a path drawn from the front down, and their distance from its outlet (m)."""
        d = np.arange(0.0, path.length, a.step)
        return np.array([path.interpolate(path.length - s).coords[0][:2] for s in d]), d

    if a.grus:
        from add_stream_grus import gru_path
        paths = {k: sample(gru_path(c, k)) for k in range(1, len(c["grus"]) + 1)}
    else:
        from nhd_reach import stream_path
        xy, d = sample(stream_path(c["project_dir"], crs))
        whole = (xy[d > a.start], d[d > a.start] - a.start)
    with nc4.Dataset(a.attributes, "a") as at:
        if "reachDist" not in at.variables:
            at.createVariable("reachDist", "f8", at["bed_elev"].dimensions, fill_value=0.0, zlib=True, complevel=4,
                              chunksizes=(*at["bed_elev"].shape[:2], 1, 1))
            at["reachDist"].long_name = "distance of a reach cell from the reach outlet, 0 off the reach"
            at["reachDist"].units = "m"
        out = np.zeros(at["bed_elev"].shape)
        for u in range(at.dimensions["gru"].size):
            xy, d = paths[int(at["gruId"][u])] if a.grus else whole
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
                print(f"grid {gid}: {cells.sum()} reach cells, {d[on].min():.0f}-{d[on].max():.0f} m from the outlet of {d[-1] + a.step:.0f} m")
        if not out.any():
            raise SystemExit(f"{a.attributes}: the reach crosses no glacier-grid cell with a bed")
        at["reachDist"][:] = out


if __name__ == "__main__":
    main()
