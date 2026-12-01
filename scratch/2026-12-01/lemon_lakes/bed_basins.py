#!/usr/bin/env python3
"""Every closed basin of Lemon Creek's glacier-grid beds that a GRU reach crosses (bed_lake.py keeps only the largest), drawn over
the NHD and YAML lakes with the modelled ice at the run's start and end.

    python scratch/2026-12-01/lemon_lakes/bed_basins.py RUN OUT.png
"""
import glob
import os
import sys

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import netCDF4 as nc4
import numpy as np
from pyproj import Transformer
from scipy.ndimage import label
from skimage.morphology import reconstruction

HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, HERE)
from add_stream_grus import gru_line, yaml_lakes  # noqa: E402
from bed_lake import sample  # noqa: E402
from compare_glacier_change import THICK4AREA  # noqa: E402
from domain_config import load_config  # noqa: E402
from glacier_cold_state import grid_transforms  # noqa: E402

run, out = sys.argv[1], sys.argv[2]
c = load_config(os.path.join(HERE, "domains", "lemon_creek_grus.yaml"))
tr, crs = grid_transforms(c["project_dir"], c["domain"], c["utm_epsg"])
c["utm_crs"] = crs
dems = sorted(glob.glob(os.path.join(HERE, "data", "external", "Copernicus_GLO30", "*.tif")))
paths = [gru_line(c, k) for k in range(1, len(c["grus"]) + 1)]
at = nc4.Dataset(os.path.join(run + "_settings", "attributes.nc"))
ann = sorted(glob.glob(os.path.join(run, "output", "*sample*_annual.nc")))[-1]
with nc4.Dataset(ann) as d:
    S = np.asarray(d["surface_elev"][:], float)
nhd = gpd.read_file(os.path.join(c["project_dir"], "shapefiles", "nhd.gpkg"), layer="waterbodies").to_crs(crs)
nhd = nhd[nhd["ftype"].isin([390, 436])] if "ftype" in nhd else nhd
lakes = yaml_lakes(c).to_crs(crs)

panels = []
for u in range(at.dimensions["gru"].size):
    for g in range(at.dimensions["grid"].size):
        gid, ny, nx = int(at["gridId"][g, u]), int(at["ny"][g, u]), int(at["nx"][g, u])
        if gid <= 0:
            continue
        bed = np.ma.filled(at["bed_elev"][:ny, :nx, g, u].astype(float), np.nan)
        valid = np.isfinite(bed)
        carved = np.where(valid, bed, -1e4)
        on_any = False
        for k, p in enumerate(paths):
            xy = np.array([p.interpolate(s).coords[0] for s in np.arange(0.0, p.length, 5.0)])
            lon, lat = Transformer.from_crs(crs, 4326, always_xy=True).transform(xy[:, 0], xy[:, 1])
            z = sample(dems, np.asarray(lon), np.asarray(lat))
            col, row = (~tr[gid]) * (xy[:, 0], xy[:, 1])
            i, j = np.floor(col).astype(int), np.floor(row).astype(int)
            on = (i >= 0) & (i < nx) & (j >= 0) & (j < ny) & np.isfinite(z)
            if on.any():
                on_any = True
                np.minimum.at(carved, (j[on], i[on]), z[on])
        if not on_any:
            continue
        seed = carved.copy(); seed[1:-1, 1:-1] = carved.max(); seed[~valid] = carved[~valid]
        depth = np.where(valid, reconstruction(seed, carved, method="erosion") - carved, 0.0)
        basins, nb = label(depth >= 0.5)
        t = tr[gid]
        cell = abs(t.a * t.e)
        hru = np.ma.filled(at["cell2hruId"][:ny, :nx, g, u], -1)
        ice0 = (S[0, :ny, :nx, g, u] - bed) > THICK4AREA
        ice1 = (S[-1, :ny, :nx, g, u] - bed) > THICK4AREA
        for b in range(1, nb + 1):
            m = basins == b
            if m.sum() * cell < 5000:
                continue
            print(f"GRU {u+1} grid {gid}: basin {b}, {m.sum()} cells {m.sum()*cell/1e6:.3f} km2, floor {np.nanmin(bed[m]):.0f} m, "
                  f"max depth {depth[m].max():.1f} m, HRUs {sorted(set(hru[m]))}, ice-free start {(m & ~ice0).sum()*cell/1e6:.3f}, "
                  f"end {(m & ~ice1).sum()*cell/1e6:.3f} km2")
        panels.append((u, gid, t, depth, basins, ice0, ice1, bed))

fig, axs = plt.subplots(1, len(panels), figsize=(6 * len(panels), 6))
for ax, (u, gid, t, depth, basins, ice0, ice1, bed) in zip(np.atleast_1d(axs), panels):
    ny, nx = depth.shape
    ext = (t.c, t.c + t.a * nx, t.f + t.e * ny, t.f)
    ax.imshow(np.where(np.isfinite(bed), bed, np.nan), extent=ext, cmap="gray", interpolation="nearest")
    im = ax.imshow(np.ma.masked_less(depth, 0.5), extent=ext, cmap="Blues", vmin=0, vmax=20, interpolation="nearest")
    xs, ys = t.c + t.a * (np.arange(nx) + 0.5), t.f + t.e * (np.arange(ny) + 0.5)
    ax.contour(xs, ys, ice0.astype(float), levels=[0.5], colors="purple", linewidths=1.5)
    ax.contour(xs, ys, ice1.astype(float), levels=[0.5], colors="magenta", linewidths=1.0, linestyles="--")
    nhd.boundary.plot(ax=ax, color="red", lw=1.2)
    lakes.boundary.plot(ax=ax, color="orange", lw=1.2)
    for p in paths:
        gpd.GeoSeries([p]).plot(ax=ax, color="navy", lw=1)
    ax.set_xlim(ext[:2]); ax.set_ylim(ext[2:])
    ax.set_title(f"GRU {u+1}, grid {gid}")
fig.colorbar(im, ax=axs, label="bed basin depth (m)", shrink=0.6)
fig.savefig(out, dpi=130)
