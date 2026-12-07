#!/usr/bin/env python3
"""Fig lemon_end: plot_glacier_end.py's Lemon Creek panels, with the stream case's reaches and lakes at the run's end on the added-data panel.

Each GRU's reach is drawn from its outlet up its open length on the last day (SUMMA reachOpenFraction: up to the lowest reachDist
cell that holds ice), the rest of its path up the bed under the ice dashed. Thomas Glacier's three lakes are drawn as their outlines, at the area they keep. A lake from the bed fills the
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
from plot_basin_setup import NAVY, HRU_LW, legend_below  # noqa: E402

LAKE, LAKE_EDGE = "#4a90d9", "#1f5f99"
WETLAND = 5


def last_day(run):
    """Each wetland's (hruId, dom index, area m2) on the run's last day, in the output's order (by GRU)."""
    with nc4.Dataset([f for f in glob.glob(os.path.join(run, "output", "*_day.nc")) if "spinup" not in f][0]) as d:
        types, ids = np.ma.filled(d["domType"][:], -1), np.asarray(d["hruId"][:]).astype(int)
        return [(ids[h], k, float(d["DOMarea_mean"][-1, h, k])) for h, k in zip(*np.nonzero(types == WETLAND))]


def end_surface(run):
    with nc4.Dataset([f for f in glob.glob(os.path.join(run, "output", "*_annual.nc")) if "spinup" not in f][0]) as d:
        return np.asarray(d["surface_elev"][-1], float)


def stream_overlay(ax, c, run, case):
    """The reaches and lakes of the stream rerun, on the added-data panel; returns lines describing them."""
    tf, crs = grid_transforms(c["project_dir"], c["domain"], c["utm_epsg"])
    c["utm_crs"] = crs
    S = end_surface(run)
    with nc4.Dataset(os.path.join(run + "_settings", "attributes.nc")) as d:
        bed, dist, hid = (np.ma.filled(d[v][:].astype(float), np.nan) for v in ("bed_elev", "reachDist", "cell2hruId"))
        mask = np.ma.filled(d["wetlandMask"][:].astype(float), 0.0) if "wetlandMask" in d.variables else np.zeros_like(bed)
        ids, nx, ny, hru_ids = (np.asarray(d[v][:]).astype(int) for v in ("gridId", "nx", "ny", "hruId"))
    ice = (S - bed) > THICK4AREA
    notes = []
    for k in range(1, len(c["grus"]) + 1):
        u = k - 1
        d_all = dist[..., u][np.isfinite(dist[..., u]) & (dist[..., u] > 0)]
        held = dist[..., u][np.isfinite(dist[..., u]) & (dist[..., u] > 0) & ice[..., u]]
        frac = 1.0 if held.size == 0 or d_all.size == 0 else float(held.min() / d_all.max())
        line = gru_path(c, k)
        line = linemerge(line) if line.geom_type == "MultiLineString" else line
        parts = list(getattr(line, "geoms", [line])) if frac >= 1 else [substring(line, line.length * (1 - frac), line.length)]
        for part in parts:
            ax.plot(*part.xy, color=NAVY, lw=2.4, zorder=7.4, solid_capstyle="round")
        if frac < 1:
            ax.plot(*substring(line, 0, line.length * (1 - frac)).xy, color=NAVY, lw=1.0, ls=(0, (3, 2)), zorder=7.3)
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
            gpd.GeoSeries([g]).plot(ax=ax, color=LAKE, edgecolor=LAKE_EDGE, linewidth=0.6, zorder=7.5)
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
                ax.imshow(np.ma.masked_where(~wet, wet), cmap=ListedColormap([LAKE]), extent=ext, alpha=0.9, interpolation="nearest", zorder=7.5)
            notes.append(f"HRU {hid_k} bed lake {area / 1e6:.3f} km2 of {cells.sum() * cell / 1e6:.3f} km2 basin, {free.sum() * cell / 1e6:.3f} km2 free")
            break
    return notes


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
        for line in stream_overlay(axes[1], load_config(cfg("lemon_creek_grus")), os.path.join(HERE, stream), "lemon_stream_grus"):
            print(line)
    axes[1].set_xlabel(""); axes[1].set_ylabel("")
    handles = [Patch(fc=pge.ICE, ec=pge.PURPLE, lw=pge.OUTLINE_LW, label=f"model glacier, end of {year}"),
               Line2D([], [], color=pge.PURPLE, lw=HRU_LW, ls="--", label="observed outline, late-summer imagery")]
    if stream != "-":
        handles += [Line2D([], [], color=NAVY, lw=2.4, label="model reach open at the end"),
                    Line2D([], [], color=NAVY, lw=1.0, ls=(0, (3, 2)), label="reach path under the ice"),
                    Patch(fc=LAKE, ec=LAKE_EDGE, lw=0.6, label="model lake at the end")]
    handles.append(Line2D([], [], color="black", lw=1.8, label="basin"))
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    legend_below(fig, axes[None, :], handles, 3)
    fig.savefig(out, dpi=250, bbox_inches="tight", pad_inches=0.05)
    print("wrote", out)


if __name__ == "__main__":
    main()
