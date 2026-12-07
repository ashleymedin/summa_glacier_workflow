#!/usr/bin/env python3
"""Fig lemon_end: plot_glacier_end.py's Lemon Creek panels, with the stream case's reaches and lakes at the run's end on the added-data panel.

Each GRU's reach is drawn from its outlet up its open length on the last day (SUMMA reachOpenFraction: up to the lowest reachDist
cell that holds ice). Thomas Glacier's three lakes are drawn as their outlines, at the area they keep; each lake from the bed gets an inset. A lake from the bed fills the
mask cells of its HRU free of ice at the end, lowest bed first, up to its last day's area (DOMarea); the part of its basin still
under ice is not drawn.

    python scratch/2026-12-01/lemon_lakes/plot_lemon_end.py OUT.pdf GENERAL_RUN:LABEL ADDED_RUN:LABEL STREAM_RUN

STREAM_RUN "-" draws the glaciers alone, without reaches and lakes.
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
import yaml
from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from shapely.ops import linemerge, substring

HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, HERE)
import plot_glacier_end as pge  # noqa: E402
from add_stream_grus import gru_path  # noqa: E402
from compare_glacier_change import THICK4AREA  # noqa: E402
from domain_config import load_config  # noqa: E402
from glacier_cold_state import grid_transforms  # noqa: E402
from plot_basin_setup import NAVY, HRU_LW, chaikin, legend_below, r_label, soft  # noqa: E402
from plot_lake_end import LAKE, LAKE_EDGE  # noqa: E402  Figure lake_end's colours

OBSERVED = "data/domain_LemonCreek_grus/observations/lake_area/lemon_lakes_2026-09-12.tif"  # lake_mask.py, Sentinel-2 12 Sep 2026
WETLAND = 5


def last_day(run):
    """Each wetland's (hruId, dom index, area m2) on the run's last day, in the output's order (by GRU)."""
    with nc4.Dataset([f for f in glob.glob(os.path.join(run, "output", "*_day.nc")) if "spinup" not in f][0]) as d:
        types, ids = np.ma.filled(d["domType"][:], -1), np.asarray(d["hruId"][:]).astype(int)
        return [(ids[h], k, float(d["DOMarea_mean"][-1, h, k])) for h, k in zip(*np.nonzero(types == WETLAND))]


def end_surface(run):
    with nc4.Dataset([f for f in glob.glob(os.path.join(run, "output", "*_annual.nc")) if "spinup" not in f][0]) as d:
        return np.asarray(d["surface_elev"][-1], float)


def stream_overlay(axes, c, run, case, labels=True):
    """The reaches and lakes of the stream rerun on each of axes (the panel and its inset); returns lines describing them and
    each bed lake's (GRU name, (x0, y0, x1, y1))."""
    tf, crs = grid_transforms(c["project_dir"], c["domain"], c["utm_epsg"])
    c["utm_crs"] = crs
    S = end_surface(run)
    with nc4.Dataset(os.path.join(run + "_settings", "attributes.nc")) as d:
        bed, dist, hid = (np.ma.filled(d[v][:].astype(float), np.nan) for v in ("bed_elev", "reachDist", "cell2hruId"))
        mask = np.ma.filled(d["wetlandMask"][:].astype(float), 0.0) if "wetlandMask" in d.variables else np.zeros_like(bed)
        ids, nx, ny, hru_ids = (np.asarray(d[v][:]).astype(int) for v in ("gridId", "nx", "ny", "hruId"))
    ice = (S - bed) > THICK4AREA
    notes, boxes = [], []
    for k in range(1, len(c["grus"]) + 1):
        u = k - 1
        d_all = dist[..., u][np.isfinite(dist[..., u]) & (dist[..., u] > 0)]
        held = dist[..., u][np.isfinite(dist[..., u]) & (dist[..., u] > 0) & ice[..., u]]
        frac = 1.0 if held.size == 0 or d_all.size == 0 else float(held.min() / d_all.max())
        line = gru_path(c, k)
        line = linemerge(line) if line.geom_type == "MultiLineString" else line
        from add_stream_grus import reach_parts
        drawn, on, _ = reach_parts(c, k)  # the reach's NHD stretches, as Figure lemonsetup draws them solid
        drawn = linemerge(drawn) if drawn.geom_type == "MultiLineString" else drawn
        mid = drawn.interpolate(0.35, normalized=True) if drawn.geom_type == "LineString" else drawn.representative_point()
        if labels:
            r_label(axes[0], mid.x, mid.y, k)  # where Figure lemonsetup labels it
        open_ = line if frac >= 1 else substring(line, line.length * (1 - frac), line.length)  # up the bed path as the ice leaves
        mapped = on.buffer(2.0)
        for geom, ls in ((open_.intersection(mapped), "-"), (open_.difference(mapped), (0, (2.2, 0.9)))):  # dashed off NHD, as lake_end
            for part in getattr(geom, "geoms", [geom]):
                if part.geom_type == "LineString" and part.length > 0:
                    for ax in axes:
                        ax.plot(*chaikin(part).xy, color=NAVY, lw=2.2, ls=ls, zorder=7.4)
        notes.append(f"R{k} {frac * line.length:.0f} of {line.length:.0f} m open")
    spec = yaml.safe_load(open(os.path.join(HERE, "cases.yaml")))[case]
    wets = spec["wetland"] if isinstance(spec["wetland"], list) else [spec["wetland"]]
    days = last_day(run)
    from add_stream_grus import yaml_lakes
    nhd = gpd.read_file(os.path.join(c["project_dir"], "shapefiles", "nhd.gpkg"), layer="waterbodies").to_crs(crs)
    outlines = list(yaml_lakes(c).to_crs(crs).geometry) + list(nhd[nhd.FTYPE.isin([390, 436])].geometry)
    for w, (h, k, area) in zip(wets, days):
        if w.get("basin") != "bed":  # an open lake at its outline, the one whose area is nearest its own
            g = min(outlines, key=lambda o: abs(o.area - w["area"]))
            for ax in axes:
                gpd.GeoSeries([g]).plot(ax=ax, color=LAKE, edgecolor="none", alpha=0.85, zorder=7.5)
            notes.append(f"HRU {h} lake {area / 1e6:.3f} km2 (fixed)")
            continue
        u, hid_k = int(w["gru"]) - 1, h
        for g in range(ids.shape[0]):
            if ids[g, u] <= 0:
                continue
            n, m = ny[g, u], nx[g, u]
            cells = (mask[:n, :m, g, u] > 0) & (hid[:n, :m, g, u] == hid_k)
            if not cells.any():
                continue
            t = tf[int(ids[g, u])]
            cell = abs(t.a * t.e)
            free = cells & ~ice[:n, :m, g, u]
            order = np.argsort(np.where(free, bed[:n, :m, g, u], np.inf), axis=None)[:min(int(free.sum()), int(np.ceil(area / cell - 1e-6)))]
            wet = np.zeros(free.shape, bool)
            wet.flat[order] = True
            ext = (t.c, t.c + t.a * m, t.f + t.e * n, t.f)
            if wet.any():
                for ax in axes:
                    ax.imshow(np.ma.masked_where(~wet, wet), cmap=ListedColormap([LAKE]), extent=ext, alpha=0.85, interpolation="nearest", zorder=7.5)
                r, q = np.nonzero(wet)
                boxes.append((c["grus"][u]["name"], (t.c + t.a * q.min(), t.f + t.e * (r.max() + 1), t.c + t.a * (q.max() + 1), t.f + t.e * r.min())))
            notes.append(f"HRU {hid_k} bed lake {area / 1e6:.3f} km2 of {cells.sum() * cell / 1e6:.3f} km2 basin, {free.sum() * cell / 1e6:.3f} km2 free")
            break
    import rasterio
    with rasterio.open(os.path.join(HERE, OBSERVED)) as r:  # the scene's open water, as lake_end's observed lake
        w, tr = r.read(1) == 1, r.transform
    xs, ys = tr.c + tr.a * (np.arange(w.shape[1]) + 0.5), tr.f + tr.e * (np.arange(w.shape[0]) + 0.5)
    for ax in axes:
        ax.contour(xs, ys, soft(w), levels=[0.5], colors=[LAKE_EDGE], linewidths=1.3, linestyles="--", zorder=9)
    return notes, boxes


def inset(ax, box, pos, size=700.0):
    """An inset at pos (axes fraction) over a box at least size m across, marked on the panel."""
    x0, y0, x1, y1 = box
    xc, yc = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    half = 0.5 * max(size, x1 - x0 + 200.0, y1 - y0 + 200.0)
    x0, y0, x1, y1 = xc - half, yc - half, xc + half, yc + half
    w, h = x1 - x0, y1 - y0
    ratio = (pos[3] * ax.bbox.height) / (pos[2] * ax.bbox.width)
    if h / w < ratio:
        y0, y1 = 0.5 * (y0 + y1) - 0.5 * w * ratio, 0.5 * (y0 + y1) + 0.5 * w * ratio
    else:
        x0, x1 = 0.5 * (x0 + x1) - 0.5 * h / ratio, 0.5 * (x0 + x1) + 0.5 * h / ratio
    ins = ax.inset_axes(pos)
    ins.set_xlim(x0, x1); ins.set_ylim(y0, y1); ins.set_xticks([]); ins.set_yticks([])
    for sp in ins.spines.values():
        sp.set_edgecolor("black"); sp.set_linewidth(0.8)
    ax.indicate_inset((x0, y0, x1 - x0, y1 - y0), ins, edgecolor="black", linewidth=0.8)
    return ins


def main():
    out, general, added, stream = sys.argv[1:5]
    from types import SimpleNamespace
    a = SimpleNamespace(contour=100.0)
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 5.6))
    cfg = lambda n: os.path.join(HERE, "domains", f"{n}.yaml")
    year, *_ = pge.panel(axes[0], cfg("lemon_creek_general_grus"), cfg("lemon_creek_grus"), os.path.join(HERE, general.split(":")[0]), general.split(":")[1], a, "a")
    pge.panel(axes[1], cfg("lemon_creek_grus"), cfg("lemon_creek_grus"), os.path.join(HERE, added.split(":")[0]), added.split(":")[1], a, "b")
    for ax, s in zip(axes, ("general", "added-data")):
        ax.set_title(f"Lemon Creek, {s} setup", fontsize=10)
    if stream != "-":
        c = load_config(cfg("lemon_creek_grus"))
        _, boxes = stream_overlay([axes[1]], dict(c), os.path.join(HERE, stream), "lemon_stream_grus")
        for (name, box), pos in zip(boxes, [(0.02, 0.12, 0.2, 0.34), (0.23, 0.12, 0.2, 0.34)]):
            ins = inset(axes[1], box, pos)
            lims = ins.get_xlim(), ins.get_ylim()  # the glaciers again, then the reaches and lakes
            pge.panel(ins, cfg("lemon_creek_grus"), cfg("lemon_creek_grus"), os.path.join(HERE, added.split(":")[0]), added.split(":")[1], a, "")
            notes, _ = stream_overlay([ins], dict(c), os.path.join(HERE, stream), "lemon_stream_grus", labels=False)
            ins.set_xlim(*lims[0]); ins.set_ylim(*lims[1]); ins.set_title(""); ins.set_xlabel(""); ins.set_ylabel("")
            for t_ in list(ins.texts) + list(ins.patches):  # panel()'s letter, scale bar and north arrow belong to the panel
                t_.remove()
            ins.text(0.03, 0.97, name.replace(" and valley", "").replace(" Glacier", ""), transform=ins.transAxes, ha="left", va="top", fontsize=6.5,
                     bbox=dict(fc="white", ec="none", alpha=0.8, pad=1), zorder=20)
        for line in notes:
            print(line)
    axes[1].set_xlabel(""); axes[1].set_ylabel("")
    handles = [Patch(fc=pge.ICE, ec=pge.PURPLE, lw=pge.OUTLINE_LW, label=f"model glacier, end of {year}"),
               Line2D([], [], color=pge.PURPLE, lw=HRU_LW, ls="--", label="observed outline, late-summer imagery")]
    if stream != "-":
        handles += [Line2D([], [], color=NAVY, lw=2.2, label=f"reach, end of {year} (dashed: not on NHD)"),
                    Patch(fc=LAKE, ec="none", alpha=0.85, label=f"model lake, end of {year}"),
                    Line2D([], [], color=LAKE_EDGE, lw=1.3, ls="--", label="observed lake, late-summer scene")]
    handles.append(Line2D([], [], color="black", lw=1.8, label="basin"))
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    legend_below(fig, axes[None, :], handles, 3)
    fig.savefig(out, dpi=250, bbox_inches="tight", pad_inches=0.05)
    print("wrote", out)


if __name__ == "__main__":
    main()
