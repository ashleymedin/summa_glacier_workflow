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
from plot_basin_setup import chaikin, NAVY, BROWN, DEBRIS_EDGE, HRU_LW, OUTLINE_LW, PURPLE, RED, legend_below, soft

HERE = os.path.dirname(os.path.abspath(__file__))
LAKE, LAKE_EDGE = "#a8d8f8", "#0e7c8c"  # a light model lake under the navy reach, the observed one a dark outline
SPREAD, SPREAD_EDGE = "#e6b862", "#b35806"  # a model delta or fan, light enough for the start pink and the end grey; the observed one a dark outline
WETLAND = 5  # SUMMA's wetland domain type
INSET = (0.56, 0.03, 0.42, 0.36)  # lower right, axes fraction


def wetland_areas(run, day=-1):
    """The stream case's wetland areas on a day of its run (m2, the last by default), in domain order."""
    with nc4.Dataset(sorted(glob.glob(os.path.join(run, "output", "*sample*_day.nc")))[-1]) as d:
        types = np.ma.filled(d["domType"][:], -1)
        return [float(d["DOMarea_mean"][day, h, k]) for h, k in zip(*np.nonzero(types == WETLAND))]


def case_spec(case):
    """A stream case's cases.yaml entry, with its forefield.json applied."""
    from forefield import apply
    with open(os.path.join(HERE, "cases.yaml")) as f:
        return apply(yaml.safe_load(f)[case])


def reach_span(case, run, end):
    """Where a stream case's reach lies on its domain's path, as (distance of its outlet up from the gauge, its length), m, at the
    run's start or end. A growing reach (reachDist) runs up to its lowest cell holding ice, as SUMMA has it; a fixed one its cases.yaml length."""
    stream = case_spec(case)["stream"]
    below = float(stream.get("grow_from", 0.0))
    with nc4.Dataset(os.path.join(run + "_settings", "attributes.nc")) as d:
        if "reachDist" not in d.variables:
            return below, float(stream["length"])
        dist, bed = (np.ma.filled(d[v][:].astype(float), 0.0) for v in ("reachDist", "bed_elev"))
    if end:
        with nc4.Dataset(sorted(glob.glob(os.path.join(run, "output", "*sample*_annual.nc")))[-1]) as d:
            surf, debris = (np.ma.filled(d[v][-1].astype(float), np.nan) for v in ("surface_elev", "debris_thick"))
    else:
        with nc4.Dataset(glob.glob(os.path.join(run, "state", "*restart*.nc"))[0]) as d:
            surf, debris = (np.ma.filled(d[v][:].astype(float), np.nan) for v in ("surface_elev", "debris_thick"))
    on = dist > 0
    ice = on & (np.nan_to_num(surf - debris - bed, nan=0.0) > THICK4AREA)
    top = dist[on].max()
    return below, min(dist[ice].min() if ice.any() else top, top)


def reach_line(config, crs, span):
    """The stretch of the domain's path (nhd.gpkg `reach_bed` and `reach`, head to gauge) a reach covers, from reach_span."""
    from nhd_reach import stream_path
    path = stream_path(load_config(config)["project_dir"], crs)
    below, length = span
    return substring(path, max(path.length - below - length, 0.0), path.length - below)


def model_cells(config, obs_config, crs, run, areas, footprints=None):
    """Each wetland's cells at the run's end on its glacier grid, the lake on the lowest free mask cells and a delta on the rest
    nearest the front along the reach, with the transform and the free area, m2; None without a wetlandMask. With footprints (an
    observed shape per wetland, or None), each wetland instead fills its observed shape and then the ice-free cells touching it,
    nearest first and lowest first, so its area can be compared with the observed one; SUMMA gives it an area, not a place."""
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
    if footprints and any(fp is not None for fp in footprints):
        open_ = (S[:n, :m, g, u] - bed[:n, :m, g, u]) <= THICK4AREA
        ii, jj = np.nonzero(open_)
        centres = [Point(t.c + t.a * (j + 0.5), t.f + t.e * (i + 0.5)) for i, j in zip(ii, jj)]
        taken, cells = np.zeros(ii.size, bool), []
        for area, fp in zip(areas, list(footprints) + [None] * len(areas)):
            k = int(np.ceil(area / cell - 1e-6))
            ref = fp if fp is not None else path
            dist = np.array([0.0 if fp is not None and fp.contains(q) else ref.distance(q) for q in centres])
            rank = np.lexsort((bed[:n, :m, g, u][ii, jj], np.round(dist / abs(t.a)), taken))[:k]
            w = np.zeros(open_.shape, bool)
            w[ii[rank], jj[rank]] = True
            taken[rank] = True
            cells.append(w)
        return t, cells, free.sum() * cell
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
    stream = case_spec(case)["stream"]
    start = path.length - float(stream["grow_from"]) if "grow_from" in stream else float(stream["length"])
    return substring(path, start, path.length).buffer(0.5 * area / (path.length - start), cap_style=2)


def fan_cells(config, crs, case, area):
    """The fan as cells of its glacier grid on the path below the stream case's reach: the cells the path crosses from the fan's
    head down, then their neighbours, until they hold its area; (transform, cells) on a grid over the fan's stretch of path."""
    from affine import Affine
    from shapely.geometry import box
    c = load_config(config)
    path = gpd.read_file(os.path.join(c["project_dir"], "shapefiles", "nhd.gpkg"), layer="reach").to_crs(crs).geometry.iloc[0]
    stream = case_spec(case)["stream"]
    start = path.length - float(stream["grow_from"]) if "grow_from" in stream else float(stream["length"])
    line = substring(path, start, path.length)
    t = next(iter(grid_transforms(c["project_dir"], c["domain"], c["utm_epsg"])[0].values()))
    d = t.a
    x0, y0, x1, y1 = line.bounds
    c0, r0 = int(np.floor((x0 - t.c) / d)) - 3, int(np.floor((t.f - y1) / d)) - 3
    m, n = int(np.ceil((x1 - x0) / d)) + 7, int(np.ceil((y1 - y0) / d)) + 7
    g = Affine(d, 0.0, t.c + c0 * d, 0.0, -d, t.f - r0 * d)
    ring, along = np.full((n, m), np.inf), np.zeros((n, m))
    for i in range(n):
        for j in range(m):
            cell = box(g.c + j * d, g.f - (i + 1) * d, g.c + (j + 1) * d, g.f - i * d)
            dist = line.distance(cell)
            ring[i, j] = 0 if dist == 0 else np.ceil(dist / d)
            along[i, j] = line.project(cell.centroid)
    order = np.lexsort((along.ravel(), ring.ravel()))[:int(round(area / d ** 2))]
    w = np.zeros((n, m), bool)
    w.flat[order] = True
    return g, w


def start_wetlands(config, crs, case):
    """A stream case's wetlands at the start: the lake's basin mask cells (transform, cells) when it has one, else its fan."""
    spec = case_spec(case)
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
    if model and model[0] in ("cells", "fan_cells"):
        t, cells = model[1], model[2]
        ext = (t.c, t.c + t.a * cells[0].shape[1], t.f + t.e * cells[0].shape[0], t.f)
        for w, colour in zip(cells, [LAKE, SPREAD] if model[0] == "cells" else [SPREAD]):
            ax.imshow(np.ma.masked_where(~w, w), cmap=ListedColormap([colour]), extent=ext, alpha=0.85, interpolation="nearest", zorder=7.5)
    elif model:
        ax.add_patch(Polygon(np.asarray(model[1].exterior.coords), fc=SPREAD, ec="none", alpha=0.9, zorder=7.5))
    if water:
        w, tr = water[0], water[1]
        xs, ys = tr.c + tr.a * (np.arange(w.shape[1]) + 0.5), tr.f + tr.e * (np.arange(w.shape[0]) + 0.5)
        ax.contour(xs, ys, soft(w), levels=[0.5], colors=[LAKE_EDGE], linewidths=1.3, linestyles="--", zorder=9)


def plain_band(config, crs):
    """The delta or fan forefield.py finds on the imagery: the stretch of the path its plain covers, at its mean width; None without one."""
    import json
    from nhd_reach import stream_path
    project = load_config(config)["project_dir"]
    f = os.path.join(project, "observations", "forefield", "forefield.json")
    if not os.path.exists(f):
        return None
    with open(f) as h:
        ff = json.load(h)
    if ff.get("kind") not in ("delta", "fan"):
        return None
    path = stream_path(project, crs)
    lo, hi = float(ff["from_gauge_m"]) - float(ff["length_m"]), float(ff["from_gauge_m"])
    return substring(path, path.length - hi, path.length - lo).buffer(0.5 * max(float(ff["plain_km2"]) * 1e6 / float(ff["length_m"]), 20.0), cap_style=2)


def water_shape(tif, crs):
    """A scene's open water (1 in the tif) as one shape in crs."""
    from rasterio.features import shapes
    from shapely.geometry import shape
    from shapely.ops import unary_union
    with rasterio.open(tif) as r:
        w = (r.read(1) == 1).astype("uint8")
        geoms = [shape(g) for g, v in shapes(w, mask=w.astype(bool), transform=r.transform) if v == 1]
        return gpd.GeoSeries([unary_union(geoms)], crs=r.crs).to_crs(crs).iloc[0] if geoms else None


def draw_plain(ax, config, crs, zorder=7.3):
    """The delta or fan forefield.py finds on the imagery (dark dashed outline): the stretch of the path its plain covers, at its mean width."""
    import json
    from nhd_reach import stream_path
    project = load_config(config)["project_dir"]
    f = os.path.join(project, "observations", "forefield", "forefield.json")
    if not os.path.exists(f):
        return None
    with open(f) as h:
        ff = json.load(h)
    if ff.get("kind") not in ("delta", "fan"):
        return None
    path = stream_path(project, crs)
    lo, hi = float(ff["from_gauge_m"]) - float(ff["length_m"]), float(ff["from_gauge_m"])  # from_gauge_m is the plain's upper end
    seg = substring(path, path.length - hi, path.length - lo)
    band = seg.buffer(0.5 * max(float(ff["plain_km2"]) * 1e6 / float(ff["length_m"]), 20.0), cap_style=2)
    ax.plot(*band.exterior.xy, color=SPREAD_EDGE, lw=1.3, ls=(0, (3, 1.5)), zorder=9)
    return ff["kind"]


def inset_box(t, w, pad=150.0):
    """An inset's box over a wetland's cells, padded and widened to the inset's shape."""
    rows, cols = np.nonzero(w)
    x0, x1 = t.c + t.a * cols.min() - pad, t.c + t.a * (cols.max() + 1) + pad
    y1, y0 = t.f + t.e * rows.min() + pad, t.f + t.e * (rows.max() + 1) - pad
    return fit_box(x0, y0, x1, y1)


def union_box(boxes):
    """One inset box over several (x0, y0, x1, y1), so a glacier's setups share it; None without any."""
    boxes = [b for b in boxes if b]
    if not boxes:
        return None
    x0, y0, x1, y1 = zip(*boxes)
    return fit_box(min(x0), min(y0), max(x1), max(y1))


def fit_box(x0, y0, x1, y1):
    """The box widened to the inset's shape about its centre."""
    aspect = INSET[3] * 5.6 / (INSET[2] * 4.6)  # the inset's height over its width, on the panel's size
    xc, yc, h = 0.5 * (x0 + x1), 0.5 * (y0 + y1), max(y1 - y0, (x1 - x0) * aspect)
    return xc - 0.5 * h / aspect, yc - 0.5 * h, xc + 0.5 * h / aspect, yc + 0.5 * h


def draw_reach(ax, config, crs, span=None, lw=2.2, zorder=7.4):
    """The reach (navy, dashed off NHD) on the domain's path: the stretch reach_span gives, or the path from the recent ice front to the gauge."""
    nhd = os.path.join(load_config(config)["project_dir"], "shapefiles", "nhd.gpkg")
    if not os.path.exists(nhd):
        return
    line = reach_line(config, crs, span) if span else gpd.read_file(nhd, layer="reach").to_crs(crs).geometry.iloc[0]
    ax.plot(*chaikin(line).xy, color=NAVY, lw=lw, ls=(0, (2.2, 0.9)), zorder=zorder)  # the bed path's 50 m staircase smoothed, as drawn only
    near = line.buffer(1.0)
    for part in gpd.read_file(nhd, layer="reach_mapped").to_crs(crs).geometry:
        on = part.intersection(near) if span else part
        for g in getattr(on, "geoms", [on]):
            if g.geom_type == "LineString" and not g.is_empty:
                ax.plot(*g.xy, color=NAVY, lw=lw, zorder=zorder)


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
    plains = set()

    def setup_config(basin, setup):
        general = basin.replace("_grus", "_general_grus") if basin.endswith("_grus") else f"{basin}_general"
        return os.path.join(HERE, "domains", f"{general if setup == 'general' else basin}.yaml")

    fan_boxes = {}  # each glacier's fans share one inset box
    for basin, setup, run, label, *stream in specs:
        if not stream or basin in observed:
            continue
        config = setup_config(basin, setup)
        crs = f"EPSG:{load_config(config)['utm_epsg']}"
        areas = wetland_areas(os.path.join(HERE, stream[0]))
        if areas and not model_cells(config, os.path.join(HERE, "domains", f"{basin}.yaml"), crs, os.path.join(HERE, stream[0]), areas):
            fan_boxes.setdefault(basin, []).append(inset_box(*fan_cells(config, crs, stream[0].split("/")[1], areas[0])))
    fan_boxes = {b: union_box(v) for b, v in fan_boxes.items()}
    for basin, setup, run, label, *stream in specs:
        i, j = basins.index(basin), setups.index(setup)
        ax = axes[i, j]
        config = setup_config(basin, setup)
        year, *_ = pge.panel(ax, config, os.path.join(HERE, "domains", f"{basin}.yaml"), os.path.join(HERE, run), label, a,
                             "abcdefgh"[i * len(setups) + j])
        ax.set_title(f"{basin.removesuffix('_grus').replace('_', ' ').title()}, {'general' if setup == 'general' else 'added-data'} setup", fontsize=10)
        crs = f"EPSG:{load_config(config)['utm_epsg']}"
        reach = (config, crs, reach_span(stream[0].split("/")[1], os.path.join(HERE, stream[0]), end=True)) if stream else \
                (os.path.join(HERE, "domains", f"{basin}.yaml"), crs, None)
        if stream:
            print(f"{basin} {setup}: reach {reach[2][1]:.0f} m at the end, its outlet {reach[2][0]:.0f} m up from the gauge")
            reach = (config, crs, (0.0, sum(reach[2])))  # drawn on down to the gauge, under its fan, as a reach under its delta
        draw_reach(ax, *reach)
        obs = os.path.join(HERE, "domains", f"{basin}.yaml")  # one observed plain per glacier, on the added-data path
        plains.add(draw_plain(ax, obs, crs))
        model, box = None, None
        if stream:
            areas = wetland_areas(os.path.join(HERE, stream[0]))
            prints = [water_shape(os.path.join(HERE, observed[basin]), crs) if basin in observed else None,
                      plain_band(os.path.join(HERE, "domains", f"{basin}.yaml"), crs)]  # drawn on the observed lake and delta
            grid = model_cells(config, os.path.join(HERE, "domains", f"{basin}.yaml"), crs, os.path.join(HERE, stream[0]), areas, prints)
            if grid:
                model = ("cells", grid[0], grid[1])
                print(f"{basin} {setup}: wetlands {', '.join(f'{x / 1e6:.4f}' for x in areas)} km2 at the end, {grid[2] / 1e6:.4f} km2 of the mask free of ice")
            elif areas:
                t, w = fan_cells(config, crs, stream[0].split("/")[1], areas[0])
                model = ("fan_cells", t, [w])
                box = fan_boxes[basin]
                print(f"{basin} {setup}: fan {areas[0] / 1e6:.4f} km2 at the end over {w.sum() * t.a ** 2 / 1e6:.4f} km2 drawn")
        water = None
        if basin in observed:
            with rasterio.open(os.path.join(HERE, observed[basin])) as r:
                water = (r.read(1) == 1, r.transform, r.bounds)
                b = r.bounds
                box = (b.left, b.bottom, b.right, b.top)
            if model and model[0] == "cells" and any(w.any() for w in model[2]):  # wide enough for the model's lake and delta too
                box = union_box([box, inset_box(model[1], np.logical_or.reduce(model[2]), pad=60.0)])
        if box:  # the wetlands are a few cells across: drawn in an inset over their box
            inset = ax.inset_axes(INSET)
            pge.panel(inset, config, os.path.join(HERE, "domains", f"{basin}.yaml"), os.path.join(HERE, run), label, a, "")
            for txt in list(inset.texts):
                txt.remove()
            inset.set_xlim(box[0], box[2])
            inset.set_ylim(box[1], box[3])
            inset.set_title("")
            draw_reach(inset, *reach)
            draw_plain(inset, obs, crs)
            draw_wetlands(inset, model, water)
            ax.indicate_inset_zoom(inset, edgecolor="black", linewidth=0.8)
        elif model:
            draw_wetlands(ax, model, None)
    handles = [Patch(fc=pge.ICE, ec=PURPLE, lw=OUTLINE_LW, label=f"model glacier, end of {year}"), Patch(fc=BROWN, ec=DEBRIS_EDGE, lw=OUTLINE_LW, alpha=0.6, label="model debris, 2 cm or more"),
               Line2D([], [], color=PURPLE, lw=HRU_LW, ls="--", label="observed outline, late-summer imagery"),
               Line2D([], [], color=RED, lw=HRU_LW, ls="--", path_effects=getattr(pge, "HALO", None), label="observed debris, late-summer imagery")]
    handles.append(Line2D([], [], color=NAVY, lw=2.2, label=f"reach, end of {year} (dashed: not on NHD)" if any(len(s) > 4 for s in specs)
                          else "reach, ice front to gauge (dashed: not on NHD)"))
    if any(len(s) > 4 for s in specs):
        handles.append(Patch(fc=LAKE, ec="none", alpha=0.85, label=f"model lake, end of {year}"))
        handles.append(Patch(fc=SPREAD, ec="none", alpha=0.85, label=f"model delta or fan, end of {year}"))
    if plains - {None}:
        handles.append(Line2D([], [], color=SPREAD_EDGE, lw=1.3, ls=(0, (3, 1.5)), label="observed delta or fan, Sentinel-2 plain"))
    if observed:
        handles.append(Line2D([], [], color=LAKE_EDGE, lw=1.3, ls="--", label="observed lake, late-summer scene"))
    handles.append(Line2D([], [], color="black", lw=1.8, label="basin"))
    fig.tight_layout(rect=(0, 0.07, 1, 1), h_pad=3.0)
    legend_below(fig, axes, handles, 3)
    os.makedirs(os.path.dirname(os.path.abspath(a.output)), exist_ok=True)
    fig.savefig(a.output, dpi=250, bbox_inches="tight", pad_inches=0.05)
    print("wrote", a.output)


if __name__ == "__main__":
    main()
