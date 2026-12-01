#!/usr/bin/env python3
"""plot_glacier_end.py's figure with the proglacial wetlands at the run's end added: the stream case's modelled lake, delta or fan,
and the open water of a late-summer scene.

Panels are plot_glacier_end.py's (basin:setup:run:label), with an optional fifth field, the stream-case rerun of the same trial whose
wetlands to draw, each its last day's area (DOMarea). With a wetlandMask the first wetland, the lake, takes the mask's cells free of ice
at the end, lowest bed first, as SUMMA fills them, and a second, the delta at its head, the next cells up. Without one the wetland is a
fan on the setup's path below the stream case's reach (cases.yaml stream length, or grow_from up from the gauge) to the gauge, as wide as its area over that length.
--observed-lake basin:tif draws the open water of acquire_lake_area.py's test (end_lake/lake_mask.py).

    ./plot_lake_end.py figs/lake_end.pdf \\
        wolverine:general:runs/wolverine_general/calibration_s43_rerun/sample_454_aligned:454 \\
        wolverine:added:runs/wolverine_added_10b/calibration_s43_rerun/sample_420_aligned:420:runs/wolverine_stream_delta/calibration_final_rerun/sample_420_delta \\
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
import yaml
from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Polygon
from shapely.geometry import Point
from shapely.ops import substring

import plot_glacier_end as pge
from compare_glacier_change import THICK4AREA
from domain_config import load_config
from glacier_cold_state import grid_transforms
from plot_basin_setup import NAVY, BROWN, DEBRIS_EDGE, HRU_LW, OUTLINE_LW, PURPLE, RED, legend_below, soft

HERE = os.path.dirname(os.path.abspath(__file__))
LAKE, LAKE_EDGE = "#4a90d9", "#17a2b8"  # the observed lake apart from the navy reach
SPREAD = "#d8a03a"  # a delta or fan, braided water over sediment
WETLAND = 5  # SUMMA's wetland domain type
INSET = (0.56, 0.03, 0.42, 0.36)  # lower right, axes fraction


def wetland_areas(run):
    """The stream case's wetland areas on its last day (m2), in domain order."""
    with nc4.Dataset(sorted(glob.glob(os.path.join(run, "output", "*sample*_day.nc")))[-1]) as d:
        types = np.ma.filled(d["domType"][:], -1)
        return [float(d["DOMarea_mean"][-1, h, k]) for h, k in zip(*np.nonzero(types == WETLAND))]


def model_cells(config, obs_config, crs, run, areas):
    """Each wetland's cells at the run's end on its glacier grid, the lake on the lowest free mask cells and a delta on the rest
    nearest the front along the reach, with the transform and the free area, m2; None without a wetlandMask."""
    c = load_config(config)
    with nc4.Dataset(os.path.join(run + "_settings", "attributes.nc")) as d:
        if "wetlandMask" not in d.variables:
            return None
        bed, mask = (np.asarray(d[v][:], float) for v in ("bed_elev", "wetlandMask"))
        ids, nx, ny = (np.asarray(d[v][:]).astype(int) for v in ("gridId", "nx", "ny"))
    with nc4.Dataset(sorted(glob.glob(os.path.join(run, "output", "*sample*_annual.nc")))[-1]) as d:
        S = np.asarray(d["surface_elev"][-1], float)
    tf, _ = grid_transforms(c["project_dir"], c["domain"], c["utm_epsg"])
    g, u = (int(i[0]) for i in np.nonzero(mask.sum(axis=(0, 1)) > 0))
    n, m = ny[g, u], nx[g, u]
    t = tf[int(ids[g, u])]
    cell = abs(t.a * t.e)
    free = (mask[:n, :m, g, u] > 0) & ((S[:n, :m, g, u] - bed[:n, :m, g, u]) <= THICK4AREA)
    order = np.argsort(np.where(free, bed[:n, :m, g, u], np.inf), axis=None)[:int(free.sum())]
    path = gpd.read_file(os.path.join(load_config(obs_config)["project_dir"], "shapefiles", "nhd.gpkg"), layer="reach").to_crs(crs).geometry.iloc[0]
    rows, cols = np.unravel_index(order, free.shape)
    along = np.array([path.project(Point(t.c + t.a * (j + 0.5), t.f + t.e * (i + 0.5))) for i, j in zip(rows, cols)])
    cells, left = [], np.ones(order.size, bool)
    for n_wet, area in enumerate(areas):
        k = min(int(np.ceil(area / cell - 1e-6)), int(left.sum()))
        pick = np.nonzero(left)[0]
        pick = pick[:k] if n_wet == 0 else pick[np.argsort(along[pick], kind="stable")[:k]]
        w = np.zeros(free.shape, bool)
        w.flat[order[pick]] = True
        left[pick] = False
        cells.append(w)
    return t, cells, free.sum() * cell


def fan_polygon(config, crs, case, area):
    """The fan on the setup's path from the end of the stream case's reach (or its grow_from up from the gauge) to the gauge,
    its area spread across that length."""
    path = gpd.read_file(os.path.join(load_config(config)["project_dir"], "shapefiles", "nhd.gpkg"), layer="reach").to_crs(crs).geometry.iloc[0]
    from forefield import apply
    with open(os.path.join(HERE, "cases.yaml")) as f:
        stream = apply(yaml.safe_load(f)[case])["stream"]
    start = path.length - float(stream["grow_from"]) if "grow_from" in stream else float(stream["length"])
    return substring(path, start, path.length).buffer(0.5 * area / (path.length - start), cap_style=2)


def start_wetlands(config, crs, case):
    """A stream case's wetlands at the start: the lake's basin mask cells (transform, cells) when it has one, else its fan."""
    from forefield import apply
    with open(os.path.join(HERE, "cases.yaml")) as f:
        spec = apply(yaml.safe_load(f)[case])
    with nc4.Dataset(os.path.join(HERE, spec["dest"], "summa_inputs", "attributes.nc")) as d:
        if "wetlandMask" in d.variables:
            mask = np.asarray(d["wetlandMask"][:], float)
            ids, nx, ny = (np.asarray(d[v][:]).astype(int) for v in ("gridId", "nx", "ny"))
            c = load_config(config)
            tf, _ = grid_transforms(c["project_dir"], c["domain"], c["utm_epsg"])
            g, u = (int(i[0]) for i in np.nonzero(mask.sum(axis=(0, 1)) > 0))
            return "mask", tf[int(ids[g, u])], mask[:ny[g, u], :nx[g, u], g, u] > 0
    w = spec["wetland"]
    return "fan", fan_polygon(config, crs, case, float(w.get("max_area") or w["area"]))


def draw_wetlands(ax, model, water):
    """The modelled lake (blue) and delta or fan (amber), and the scene's open water (dashed), on one axes."""
    if model and model[0] == "cells":
        t, cells = model[1], model[2]
        ext = (t.c, t.c + t.a * cells[0].shape[1], t.f + t.e * cells[0].shape[0], t.f)
        for w, colour in zip(cells, [LAKE, SPREAD]):
            ax.imshow(np.ma.masked_where(~w, w), cmap=ListedColormap([colour]), extent=ext, alpha=0.85, interpolation="nearest", zorder=7.5)
    elif model:
        ax.add_patch(Polygon(np.asarray(model[1].exterior.coords), fc=SPREAD, ec="none", alpha=0.9, zorder=7.5))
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
    p.add_argument("--observed-lake", action="append", default=[], help="basin:tif of a scene's open water (1 water)")
    a = p.parse_args()
    specs = [r.split(":") for r in a.runs]
    observed = dict(o.split(":", 1) for o in a.observed_lake)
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
        model, box = None, None
        if stream:
            areas = wetland_areas(os.path.join(HERE, stream[0]))
            grid = model_cells(config, os.path.join(HERE, "domains", f"{basin}.yaml"), crs, os.path.join(HERE, stream[0]), areas)
            if grid:
                model = ("cells", grid[0], grid[1])
                print(f"{basin} {setup}: wetlands {', '.join(f'{x / 1e6:.4f}' for x in areas)} km2 at the end, {grid[2] / 1e6:.4f} km2 of the mask free of ice")
            elif areas:
                fan = fan_polygon(config, crs, stream[0].split("/")[1], areas[0])
                model = ("fan", fan)
                pad = 250.0
                x0, y0, x1, y1 = fan.bounds
                box = (x0 - pad, y0 - pad, x1 + pad, y1 + pad)
                print(f"{basin} {setup}: fan {areas[0] / 1e6:.4f} km2 at the end over {fan.area / 1e6:.4f} km2 drawn")
        water = None
        if basin in observed:
            with rasterio.open(os.path.join(HERE, observed[basin])) as r:
                water = (r.read(1) == 1, r.transform, r.bounds)
                b = r.bounds
                box = (b.left, b.bottom, b.right, b.top)
        if box:  # the wetlands are a few cells across: drawn in an inset over their box
            inset = ax.inset_axes(INSET)
            pge.panel(inset, config, os.path.join(HERE, "domains", f"{basin}.yaml"), os.path.join(HERE, run), label, a, "")
            for txt in list(inset.texts):
                txt.remove()
            inset.set_xlim(box[0], box[2])
            inset.set_ylim(box[1], box[3])
            inset.set_title("")
            draw_reach(inset, os.path.join(HERE, "domains", f"{basin}.yaml"), crs)
            draw_wetlands(inset, model, water)
            ax.indicate_inset_zoom(inset, edgecolor="black", linewidth=0.8)
        elif model:
            draw_wetlands(ax, model, None)
    handles = [Patch(fc=pge.ICE, ec=PURPLE, lw=OUTLINE_LW, label=f"model glacier, end of {year}"), Patch(fc=BROWN, ec=DEBRIS_EDGE, lw=OUTLINE_LW, alpha=0.6, label="model debris, 2 cm or more"),
               Line2D([], [], color=PURPLE, lw=HRU_LW, ls="--", label="observed outline, late-summer imagery"),
               Line2D([], [], color=RED, lw=HRU_LW, ls="--", path_effects=getattr(pge, "HALO", None), label="observed debris, late-summer imagery")]
    handles.append(Line2D([], [], color=NAVY, lw=2.2, label="reach, ice front to gauge (dashed: not on NHD)"))
    handles.append(Line2D([], [], marker="o", ms=8, mfc="none", mec="#f1c40f", mew=2.0, ls="none", label="recent ice front"))
    if any(len(s) > 4 for s in specs):
        handles.append(Patch(fc=LAKE, ec=LAKE_EDGE, lw=OUTLINE_LW, alpha=0.75, label=f"model lake, end of {year}"))
        handles.append(Patch(fc=SPREAD, ec="none", alpha=0.85, label=f"model delta or fan, end of {year}"))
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
