#!/usr/bin/env python3
"""plot_glacier_end.py's figure with the proglacial lake at the run's end added: the stream case's modelled lake and the open water
of a late-summer scene.

Panels are plot_glacier_end.py's (basin:setup:run:label), with an optional fifth field, the stream-case rerun of the same trial whose
lake to draw. The modelled lake is its last day's wetland area (DOMarea at --lake-index) laid on the wetlandMask cells free of ice at the
end, lowest bed first, as SUMMA fills them; --observed-lake basin:tif draws the open water of acquire_lake_area.py's test (end_lake/lake_mask.py).

    ./plot_lake_end.py figs/lake_end.pdf \\
        wolverine:general:runs/wolverine_general/calibration_s43_rerun/sample_454_aligned:454 \\
        wolverine:added:runs/wolverine_added_10b/calibration_s43_rerun/sample_420_aligned:420:runs/wolverine_stream_delta/calibration_final_rerun/sample_420_fetch \\
        ... --observed-lake wolverine:data/domain_Wolverine/observations/lake_area/wolverine_lake_2026-09-22.tif
"""

import argparse
import glob

import geopandas as gpd
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import netCDF4 as nc4
import numpy as np
import rasterio
from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import plot_glacier_end as pge
from compare_glacier_change import THICK4AREA
from domain_config import load_config
from glacier_cold_state import grid_transforms
from plot_basin_setup import NAVY, BROWN, DEBRIS_EDGE, HRU_LW, OUTLINE_LW, PURPLE, RED, legend_below, soft

HERE = os.path.dirname(os.path.abspath(__file__))
LAKE, LAKE_EDGE = "#4a90d9", "#17a2b8"  # the observed lake apart from the navy reach
INSET = (0.56, 0.03, 0.42, 0.36)  # lower right, axes fraction


def model_lake(config, run, index):
    """The lake's cells at the run's end on its glacier grid (transform, mask), with its modelled and largest open area, m2."""
    c = load_config(config)
    with nc4.Dataset(os.path.join(run + "_settings", "attributes.nc")) as d:
        bed, mask = (np.asarray(d[v][:], float) for v in ("bed_elev", "wetlandMask"))
        ids, nx, ny = (np.asarray(d[v][:]).astype(int) for v in ("gridId", "nx", "ny"))
    with nc4.Dataset(sorted(glob.glob(os.path.join(run, "output", "*sample*_annual.nc")))[-1]) as d:
        S = np.asarray(d["surface_elev"][-1], float)
    with nc4.Dataset(sorted(glob.glob(os.path.join(run, "output", "*sample*_day.nc")))[-1]) as d:
        area = float(d["DOMarea_mean"][-1, index[0], index[1]])
    tf, _ = grid_transforms(c["project_dir"], c["domain"], c["utm_epsg"])
    g, u = (int(i[0]) for i in np.nonzero(mask.sum(axis=(0, 1)) > 0))
    n, m = ny[g, u], nx[g, u]
    t = tf[int(ids[g, u])]
    cell = abs(t.a * t.e)
    free = (mask[:n, :m, g, u] > 0) & ((S[:n, :m, g, u] - bed[:n, :m, g, u]) <= THICK4AREA)
    order = np.argsort(np.where(free, bed[:n, :m, g, u], np.inf), axis=None)[:int(np.ceil(area / cell - 1e-6))]
    lake = np.zeros(free.shape, bool)
    lake.flat[order] = True
    return t, lake & free, area, free.sum() * cell


def draw_lake(ax, lake, water):
    """The modelled lake's cells (filled) and the scene's open water (dashed) on one axes."""
    if lake:
        t, cells = lake[0], lake[1]
        ext = (t.c, t.c + t.a * cells.shape[1], t.f + t.e * cells.shape[0], t.f)
        ax.imshow(np.ma.masked_where(~cells, cells), cmap=ListedColormap([LAKE]), extent=ext, alpha=0.8, interpolation="nearest", zorder=7.5)
    if water:
        w, tr = water[0], water[1]
        xs, ys = tr.c + tr.a * (np.arange(w.shape[1]) + 0.5), tr.f + tr.e * (np.arange(w.shape[0]) + 0.5)
        ax.contour(xs, ys, soft(w), levels=[0.5], colors=[LAKE_EDGE], linewidths=HRU_LW, linestyles="--", zorder=7.7)


def draw_reach(ax, obs_config, crs):
    """The reach from the recent ice front to the gauge (navy, dashed off NHD) and the front (yellow ring), the added-data domain's on both setups."""
    nhd = os.path.join(load_config(obs_config)["project_dir"], "shapefiles", "nhd.gpkg")
    if not os.path.exists(nhd):
        return
    full = gpd.read_file(nhd, layer="reach").to_crs(crs).geometry.iloc[0]
    ax.plot(*full.xy, color=NAVY, lw=2.2, ls=(0, (2.2, 0.9)), zorder=7.4)
    for part in gpd.read_file(nhd, layer="reach_mapped").to_crs(crs).geometry:
        for g in getattr(part, "geoms", [part]):
            ax.plot(*g.xy, color=NAVY, lw=2.2, zorder=7.4)
    tf = gpd.read_file(nhd, layer="terminus").to_crs(crs).geometry.iloc[0]
    ax.plot(tf.x, tf.y, marker="o", ms=8, mfc="none", mec="#f1c40f", mew=2.0, ls="none", zorder=7.8)


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("output", help="figure to write (.pdf or .png)")
    p.add_argument("runs", nargs="+", help="basin:setup:run:label[:stream_run], row by row (setup general or added)")
    p.add_argument("--contour", type=float, default=100.0, help="contour interval, m")
    p.add_argument("--lake-index", default="0:3", help="hru:dom (0-based) of the lake in the stream case's output")
    p.add_argument("--observed-lake", action="append", default=[], help="basin:tif of a scene's open water (1 water)")
    a = p.parse_args()
    specs = [r.split(":") for r in a.runs]
    observed = dict(o.split(":", 1) for o in a.observed_lake)
    index = tuple(int(i) for i in a.lake_index.split(":"))
    basins = list(dict.fromkeys(s[0] for s in specs))
    setups = list(dict.fromkeys(s[1] for s in specs))
    fig, axes = plt.subplots(len(basins), len(setups), figsize=(max(4.6 * len(setups), 6.6), 5.6 * len(basins)), squeeze=False)
    for basin, setup, run, label, *stream in specs:
        i, j = basins.index(basin), setups.index(setup)
        ax = axes[i, j]
        general = basin.replace("_grus", "_general_grus") if basin.endswith("_grus") else f"{basin}_general"
        config = os.path.join(HERE, "domains", f"{general if setup == 'general' else basin}.yaml")
        year, *_ = pge.panel(ax, config, os.path.join(HERE, "domains", f"{basin}.yaml"), os.path.join(HERE, run), label, a,
                             "abcdefgh"[i * len(setups) + j])
        ax.set_title(f"{basin.removesuffix('_grus').replace('_', ' ').title()}, {'general' if setup == 'general' else 'added-data'} setup", fontsize=10)
        crs = f"EPSG:{load_config(config)['utm_epsg']}"
        draw_reach(ax, os.path.join(HERE, "domains", f"{basin}.yaml"), crs)
        lake = model_lake(config, os.path.join(HERE, stream[0]), index) if stream else None
        water = None
        if basin in observed:
            with rasterio.open(os.path.join(HERE, observed[basin])) as r:
                water = (r.read(1) == 1, r.transform, r.bounds)
        if lake:
            print(f"{basin} {setup}: model lake {lake[2] / 1e6:.4f} km2 at the end, {lake[3] / 1e6:.4f} km2 of its basin free of ice")
        if water:  # the lake is a few cells across: drawn in an inset over the scene's box
            inset = ax.inset_axes(INSET)
            pge.panel(inset, config, os.path.join(HERE, "domains", f"{basin}.yaml"), os.path.join(HERE, run), label, a, "")
            for txt in list(inset.texts):
                txt.remove()
            b = water[2]
            inset.set_xlim(b.left, b.right)
            inset.set_ylim(b.bottom, b.top)
            inset.set_title("")
            draw_reach(inset, os.path.join(HERE, "domains", f"{basin}.yaml"), crs)
            draw_lake(inset, lake, water)
            ax.indicate_inset_zoom(inset, edgecolor="black", linewidth=0.8)
        elif lake:
            draw_lake(ax, lake, None)
    handles = [Patch(fc=pge.ICE, ec=PURPLE, lw=OUTLINE_LW, label=f"model glacier, end of {year}"), Patch(fc=BROWN, ec=DEBRIS_EDGE, lw=OUTLINE_LW, alpha=0.6, label="model debris, 2 cm or more"),
               Line2D([], [], color=PURPLE, lw=HRU_LW, ls="--", label="observed outline, late-summer imagery"),
               Line2D([], [], color=RED, lw=HRU_LW, ls="--", path_effects=getattr(pge, "HALO", None), label="observed debris, late-summer imagery")]
    handles.append(Line2D([], [], color=NAVY, lw=2.2, label="reach, ice front to gauge (dashed: not on NHD)"))
    handles.append(Line2D([], [], marker="o", ms=8, mfc="none", mec="#f1c40f", mew=2.0, ls="none", label="recent ice front"))
    if any(len(s) > 4 for s in specs):
        handles.append(Patch(fc=LAKE, ec=LAKE_EDGE, lw=OUTLINE_LW, alpha=0.75, label=f"model lake, end of {year}"))
    if observed:
        handles.append(Line2D([], [], color=LAKE_EDGE, lw=HRU_LW, ls="--", label="observed lake, late-summer scene"))
    handles.append(Line2D([], [], color="black", lw=1.8, label="basin"))
    fig.tight_layout(rect=(0, 0.07, 1, 1), h_pad=3.0)
    legend_below(fig, axes, handles, 3)
    os.makedirs(os.path.dirname(os.path.abspath(a.output)), exist_ok=True)
    fig.savefig(a.output, dpi=250, bbox_inches="tight", pad_inches=0.05)
    print("wrote", a.output)


if __name__ == "__main__":
    main()
