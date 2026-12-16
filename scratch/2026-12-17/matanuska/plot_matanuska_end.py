#!/usr/bin/env python3
"""Fig matanuska_end: Matanuska's glaciers at the start of the general setup and as observed at the end of WY2026, before any run.

Drawn as plot_glacier_end.py, without the model's end: (a) the basin, (b) Matanuska Glacier's tongue.
  start glacier      the general setup's glacier cells (domain types 2-4 of domain_Matanuska_domain_type.tif), shaded; debris (type 4) brown
  observed outline   the RGI 6.0 glaciers in the basin (no USGS survey here) brought to the last two late-summer Sentinel-2 scenes of
                     check_glacier_imagery.py: less the cells mostly not ice that join the ground outside through such cells,
                     but for those the setup starts as debris, whose ice the scenes cannot see (plot_glacier_end.py's rule)

    python scratch/2026-12-17/matanuska/plot_matanuska_end.py OUT.pdf
"""
import glob
import os
import sys

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio
from matplotlib.colors import LightSource
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from rasterio.features import geometry_mask
from scipy.ndimage import label

HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, HERE)
from domain_config import load_config  # noqa: E402
from glacier_rasters import image_ice_fraction  # noqa: E402
from plot_basin_setup import (BROWN, CONTOUR, CONTOUR_INDEX, DEBRIS_EDGE, DIM_ALPHA, HILL_VMIN, HRU_LW, ICE_ALPHA, ICE_FILL,  # noqa: E402
                              OUTLINE_LW, PURPLE, VERT_EXAG, chaikin, legend_below, on_grid, soft)

TONGUE = (-147.7000, 61.7450, 9000.0)  # lon, lat and half width (m) of panel (b)


def main():
    out = sys.argv[1]
    c = load_config(os.path.join(HERE, "domains", "matanuska.yaml"))
    project, name = c["project_dir"], c["domain"]
    glac = os.path.join(project, "attributes", "glaciers")
    with rasterio.open(os.path.join(project, "attributes", "elevation", "dem", f"domain_{name}_glacier_elv_utm.tif")) as like:
        dem = like.read(1, masked=True).filled(np.nan).astype(float)
        tr, shape = like.transform, like.shape
        dtype = on_grid(os.path.join(glac, f"domain_{name}_domain_type.tif"), like)
        rgi = on_grid(os.path.join(glac, f"domain_{name}_rgi_id.tif"), like).astype(int)
        basin = gpd.read_file(glob.glob(os.path.join(project, "shapefiles", "river_basins", "*.shp"))[0]).to_crs(like.crs)
        in_basin = geometry_mask(list(basin.geometry), transform=tr, invert=True, out_shape=shape)
        scenes = sorted(glob.glob(os.path.join(project, "observations", "imagery", "imagery_*.tif")))[-2:]
        frac = image_ice_fraction(scenes, like, shape)
    start = (dtype >= 2) & (dtype <= 4) & in_basin
    start_debris = (dtype == 4) & in_basin
    inside = (rgi > 0) & in_basin
    bare = inside & (frac < 0.5)
    parts, _ = label(~inside | (bare & ~start_debris))
    ground = np.isin(parts, np.unique(parts[~inside])) & inside
    observed = inside & ~ground
    dates = [os.path.basename(s)[:-4].split("_")[-1] for s in scenes]
    cell = abs(tr.a * tr.e) / 1e6
    print(f"start glacier {start.sum() * cell:.1f} km2 (debris {start_debris.sum() * cell:.1f}); RGI 6.0 in basin {inside.sum() * cell:.1f} km2; "
          f"observed {observed.sum() * cell:.1f} km2 from {', '.join(dates)}")

    xs = tr.c + tr.a * (np.arange(shape[1]) + 0.5)
    ys = tr.f + tr.e * (np.arange(shape[0]) + 0.5)
    extent = (tr.c, tr.c + tr.a * shape[1], tr.f + tr.e * shape[0], tr.f)
    hill = LightSource(315, 40).hillshade(np.where(np.isfinite(dem), dem, np.nanmin(dem)), vert_exag=VERT_EXAG, dx=abs(tr.a), dy=abs(tr.e))
    x0, y0, x1, y1 = basin.total_bounds
    pad = 0.04 * max(x1 - x0, y1 - y0)
    from pyproj import Transformer
    tx, ty = Transformer.from_crs(4326, like.crs, always_xy=True).transform(TONGUE[0], TONGUE[1])
    frames = [(x0 - pad, y0 - pad, x1 + pad, y1 + pad, 500.0, 20000), (tx - TONGUE[2], ty - TONGUE[2], tx + TONGUE[2], ty + TONGUE[2], 100.0, 2000)]

    fig, axes = plt.subplots(1, 2, figsize=(11.0, 5.4), gridspec_kw=dict(width_ratios=[1.45, 1]))
    for k, (ax, (l, b, r, t, step, bar)) in enumerate(zip(axes, frames)):
        rows = slice(max(int((tr.f - t) / -tr.e), 0), min(int((tr.f - b) / -tr.e) + 1, shape[0]))
        cols = slice(max(int((l - tr.c) / tr.a), 0), min(int((r - tr.c) / tr.a) + 1, shape[1]))
        ax.imshow(hill, cmap="gray", vmin=HILL_VMIN, vmax=1.0, extent=extent, zorder=0)
        ax.imshow(np.ones(shape), cmap="gray_r", vmin=0, vmax=1.3, alpha=DIM_ALPHA, extent=extent, zorder=0.2)
        sub = dem[rows, cols]
        levels = np.arange(np.floor(np.nanmin(sub) / step) * step, np.nanmax(sub) + step, step)
        index = levels % (5 * step) == 0
        ax.contour(xs[cols], ys[rows], sub, levels=levels[~index], colors=CONTOUR, linewidths=0.4, zorder=2.5)
        ax.contour(xs[cols], ys[rows], sub, levels=levels[index], colors=CONTOUR_INDEX, linewidths=0.8, zorder=2.5)
        for mask, fill, edge, z in ((start, ICE_FILL, PURPLE, 2), (start_debris, BROWN, DEBRIS_EDGE, 4)):
            m = soft(mask[rows, cols])
            ax.contourf(xs[cols], ys[rows], m, levels=[0.5, 1.5], colors=[fill], alpha=ICE_ALPHA if z == 2 else 0.5, zorder=z)
            ax.contour(xs[cols], ys[rows], m, levels=[0.5], colors=[edge], linewidths=OUTLINE_LW, zorder=z + 0.5)
        ax.contour(xs[cols], ys[rows], soft(observed[rows, cols]), levels=[0.5], colors=[PURPLE], linewidths=HRU_LW if k else 0.9,
                   linestyles="--", zorder=6)
        basin.set_geometry(basin.geometry.map(chaikin)).boundary.plot(ax=ax, color="black", linewidth=1.8, zorder=8)
        if k == 0:
            ax.add_patch(Rectangle((frames[1][0], frames[1][1]), 2 * TONGUE[2], 2 * TONGUE[2], fill=False, ec="#ffd92f", lw=1.6, ls="--", zorder=9))
        ax.set_xlim(l, r); ax.set_ylim(b, t); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
        ax.set_xlabel(""); ax.set_ylabel("")
        bx, by = l + 0.05 * (r - l), b + 0.05 * (t - b)
        ax.add_patch(Rectangle((bx - 0.015 * (r - l), by - 0.012 * (t - b)), bar + 0.03 * (r - l), 0.06 * (t - b), fc="white", alpha=0.75, ec="none", zorder=11))
        ax.plot([bx, bx + bar], [by, by], color="black", lw=3, zorder=12, solid_capstyle="butt")
        ax.text(bx + bar / 2, by + 0.014 * (t - b), f"{bar // 1000} km", ha="center", fontsize=7, zorder=12)
        ax.text(0.02, 0.98, f"({'ab'[k]})", transform=ax.transAxes, ha="left", va="top", fontsize=11, fontweight="bold", zorder=20,
                bbox=dict(fc="white", ec="none", alpha=0.8, pad=1.5))
    axes[0].set_title("Matanuska River above Palmer", fontsize=10)
    axes[1].set_title("Matanuska Glacier's tongue", fontsize=10)
    handles = [Patch(fc=ICE_FILL, ec=PURPLE, lw=OUTLINE_LW, alpha=ICE_ALPHA, label="general setup's glacier at the start"),
               Patch(fc=BROWN, ec=DEBRIS_EDGE, lw=OUTLINE_LW, alpha=0.5, label="its debris at the start"),
               Line2D([], [], color=PURPLE, lw=HRU_LW, ls="--", label=f"observed outline, Sentinel-2 {' and '.join(dates)}"),
               Line2D([], [], color="black", lw=1.8, label="basin")]
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    legend_below(fig, axes[None, :], handles, 2)
    fig.savefig(out, dpi=250, bbox_inches="tight", pad_inches=0.05)
    print("wrote", out)


if __name__ == "__main__":
    main()
