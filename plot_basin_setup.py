#!/usr/bin/env python3
"""Plot a basin's setup: surface contours and hillshade, glacier outlines and the room they may advance into, the basin and its HRUs,
and the gauge, for each setup (the general domain and the added-data domain) of each basin.

One panel per basin (rows) and setup (columns), in the domain's UTM grid. Layers, from the domain folders the setup steps write:

  surface and contours   attributes/elevation/dem/domain_<name>_glacier_elv_utm.tif, every --contour metres
  glacier outlines       attributes/glaciers/domain_<name>_rgi_id.tif (the start outlines, purple)
  advance room           domain_<name>_rgi_id_extend.tif beyond them (pink), the cells a glacier may flow into
  basin, HRUs, gauge     shapefiles/river_basins, shapefiles/catchment, and the YAML's pour_point

and, with the flags, --grids (the extent of each glacier's flow-model grid), --stations (the USGS weather stations in
observations/stations; the added-data panels only) and --streams (the NHD streams and lakes of shapefiles/nhd.gpkg, acquire_nhd.py, inside the basin,
and the YAML's terminus-to-gauge windows, dashed).

    ./plot_basin_setup.py figs/setups.pdf
    ./plot_basin_setup.py figs/setups_streams.pdf --basins wolverine --setups added --streams --stations
"""

import argparse
import glob
import os

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import netCDF4 as nc4
import numpy as np
import pandas as pd
import rasterio
from scipy.ndimage import distance_transform_edt, gaussian_filter, label
from matplotlib import patheffects
from matplotlib.colors import LightSource
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle, Polygon as MplPolygon
from rasterio.features import geometry_mask
from rasterio.warp import Resampling, reproject
from shapely.geometry import LineString, Point, Point, Polygon, box
from shapely.ops import substring

from domain_config import load_config

HERE = os.path.dirname(os.path.abspath(__file__))
PURPLE, PINK, RED, BLUE, GREEN, ORANGE, BROWN = "#7b2d8e", "#e8629c", "#c0392b", "#1f78b4", "#1a9850", "#e08214", "#a8773f"
GLACIER_NAMES = {101104: "\nLemon Creek Glacier", 101105: "\nPtarmigan Glacier", 101506: "\nThomas Glacier"}  # under the RGI id
NAVY = "#08306b"  # the stream from the ice front, or the reaches of the GRUs
YELLOW = "#ffd400"  # the proglacial image's area
GRU_EDGE, GRU_LS = "#4d4d4d", (0, (6, 2, 1.5, 2))  # dash-dot grey, apart from the streams and the basin
SKY = "#56b4e9"  # the on-ice station
CONTOUR, CONTOUR_INDEX = "#8a8a8a", "#5a5a5a"  # contour lines and the labelled ones, the same in both figures
OUTLINE_LW, DEBRIS_EDGE = 0.5, "#6b3a12"  # glacier, debris and advance-room outlines, one width in both figures
HRU_LW = 1.8  # the observed outlines of plot_glacier_end.py
HRU_LINE_LW = 0.7  # the HRU lines, thin enough to see what lies under them
DIM_ALPHA = 0.15  # opacity of the grey over the hillshade, the same in both figures
HILL_VMIN = -0.3  # the hillshade's black point; below 0 its darkest slopes stay mid-grey
VERT_EXAG = 1.0  # hillshade relief exaggeration, the same in both figures
ICE_ALPHA = 0.55  # its opacity over the hillshade, the same in both figures
ICE_FILL = "#d9c3e3"  # glacier ice, a light shade of PURPLE (here the start, in plot_glacier_end.py the model's end)
HALO = [patheffects.withStroke(linewidth=2.0, foreground="white")]  # station labels stay legible on dark hillshade
ON_ICE_SITES = ("B",)  # Site B, the on-ice weather station of the 2024 campaign


def legend_below(fig, axes, handles, ncol):
    """The legend just under the lowest panel, whose equal aspect leaves its box short of the space tight_layout gave it."""
    fig.canvas.draw()
    bottom = min(ax.get_position().y0 for ax in axes.flat)
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, bottom - 0.01), ncol=ncol, fontsize=7.5, frameon=False)


def on_ice_sites(source):
    """The on-ice weather stations of the campaign in a domain's observations, as dicts of lat, lon and elev; none if it has no campaign."""
    path = os.path.join(source, "observations", "campaigns", "wilson_2024", "site_locations.csv")
    if not os.path.exists(path):
        return []
    t = pd.read_csv(path, skipinitialspace=True)
    t.columns = ["site", "lat", "lon", "elev"]
    return [{"lat": float(r.lat), "lon": float(r.lon), "elev": str(r.elev).strip()} for r in t.itertuples() if str(r.site).strip() in ON_ICE_SITES]


STAKE_SITES = os.path.join(HERE, "data", "external", "USGS_massBalance", "Glacier_Mass_Balance_Sites", "Glacier_Mass_Balance_Data_Sites.csv")  # USGS release 10.5066/F7HD7SRF
STAKE_MIN_ELEV = 800.0  # correct_forcing_to_station.py --stake-min-elev


def used_stakes(source, c, name):
    """The mass-balance stakes with a winter balance from the first water year of the run on, as (lon, lat, fitted): fitted when the
    stake lies above STAKE_MIN_ELEV, where the added-data forcing correction fits its winter balance (below it, winter melt and rain
    leave the winter balance short of the snowfall, and the stake enters only the USGS glacier-wide balances).  Positions are the
    USGS site locations; none without the site file or stake record."""
    if not c.get("stakes") or not os.path.exists(STAKE_SITES):
        return []
    rec = pd.read_csv(os.path.join(source, c["stakes"]))
    first = int(str(c.get("cold_start", "1900-10"))[:4]) + 1  # water year of the first forcing October
    rec = rec[(rec["Year"] >= first) & rec["bw"].notna()].assign(site_name=lambda t: t["site_name"].astype(str).str.strip())
    used = set(rec["site_name"])
    fitted = set(rec.loc[rec["elevation"] > STAKE_MIN_ELEV, "site_name"])
    sites = pd.read_csv(STAKE_SITES)
    sites = sites[(sites["Glacier"] == name) & (sites["Type"] == "Glaciological")]
    sites = sites.assign(site_name=sites["site_name"].astype(str).str.strip()).drop_duplicates("site_name")
    missing = used - set(sites["site_name"])
    if missing:
        print(f"{name}: no USGS position for stakes {sorted(missing)}")
    return [(float(r.longitude), float(r.latitude), r.site_name in fitted) for r in sites.itertuples() if r.site_name in used]


def on_grid(path, like):
    """A raster resampled (nearest) onto the grid of the open raster `like`."""
    out = np.zeros(like.shape, dtype=np.float64)
    with rasterio.open(path) as src:
        reproject(rasterio.band(src, 1), out, dst_transform=like.transform, dst_crs=like.crs, resampling=Resampling.nearest)
    return out


def soft(mask, sigma=1.0):
    """A boolean raster as a blurred 0-1 field, so its 0.5 contour is a smooth outline (display only)."""
    return gaussian_filter(mask.astype(float), sigma)


def chaikin(geom, n=3):
    """A line or polygon with its corners cut n times (display only); the staircase of a raster outline becomes a smooth curve."""
    def cut(xy, closed):
        for _ in range(n):
            xy = np.asarray(xy)
            a, b = (xy, np.roll(xy, -1, axis=0)) if closed else (xy[:-1], xy[1:])
            q = np.empty((2 * len(a), 2))
            q[0::2], q[1::2] = 0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b
            xy = q if closed else np.vstack([xy[:1], q, xy[-1:]])
        return xy
    if geom.geom_type in ("MultiPolygon", "GeometryCollection", "MultiLineString"):
        return geom.__class__([chaikin(g, n) for g in geom.geoms])
    if geom.geom_type == "Polygon":
        return Polygon(cut(geom.exterior.coords[:-1], True), [cut(r.coords[:-1], True) for r in geom.interiors])
    return LineString(cut(geom.coords, geom.coords[0] == geom.coords[-1]))


def panel(ax, config, a, setup, keep_out, letter, front_project=None, front_reach=True):
    c = load_config(config)
    project, name = c["project_dir"], c["domain"]
    with rasterio.open(os.path.join(project, "attributes", "elevation", "dem", f"domain_{name}_glacier_elv_utm.tif")) as r:
        dem = r.read(1, masked=True).filled(np.nan).astype(float)
        tr, crs, shape = r.transform, r.crs, r.shape
        like = r
        glc = on_grid(os.path.join(project, "attributes", "glaciers", f"domain_{name}_rgi_id.tif"), like) > 0
        ext = on_grid(os.path.join(project, "attributes", "glaciers", f"domain_{name}_rgi_id_extend.tif"), like) > 0
        debris = on_grid(os.path.join(project, "attributes", "glaciers", f"domain_{name}_domain_type.tif"), like) == 4
    basin = gpd.read_file(glob.glob(os.path.join(project, "shapefiles", "river_basins", "*.shp"))[0]).to_crs(crs)
    hrus = gpd.read_file(os.path.join(project, "shapefiles", "catchment", f"{name}_HRUs_elevation.shp")).to_crs(crs)
    smooth_hrus = hrus.set_geometry(hrus.geometry.map(chaikin))
    smooth_basin = basin.set_geometry(basin.geometry.map(chaikin))
    outside = ~geometry_mask(list(basin.geometry), transform=tr, invert=True, out_shape=shape)
    x0, y0, x1, y1 = basin.total_bounds
    pad = 0.06 * max(x1 - x0, y1 - y0)
    extent = (tr.c, tr.c + tr.a * shape[1], tr.f + tr.e * shape[0], tr.f)
    rows, cols = np.nonzero(np.isfinite(dem))  # the surface's valid cells; beyond them the raster is empty
    valid = (tr.c + tr.a * (cols.min() + 1), tr.f + tr.e * (rows.max() - 1), tr.c + tr.a * (cols.max() - 1), tr.f + tr.e * (rows.min() + 1))
    left, bottom, right, top = max(x0 - pad, valid[0]), max(y0 - pad, valid[1]), min(x1 + pad, valid[2]), min(y1 + pad, valid[3])
    xs = tr.c + tr.a * (np.arange(shape[1]) + 0.5)
    ys = tr.f + tr.e * (np.arange(shape[0]) + 0.5)
    filled = np.where(np.isfinite(dem), dem, np.nanmin(dem))
    shade = LightSource(315, 40).hillshade(filled, vert_exag=VERT_EXAG, dx=abs(tr.a), dy=abs(tr.e))
    ax.imshow(shade, cmap="gray", vmin=HILL_VMIN, vmax=1.0, extent=extent, zorder=0)
    levels = np.arange(np.floor(np.nanmin(dem) / a.contour) * a.contour, np.nanmax(dem) + a.contour, a.contour)
    index = levels % (5 * a.contour) == 0
    ax.contour(xs, ys, dem, levels=levels[~index], colors=CONTOUR, linewidths=0.4, zorder=1)
    labelled = ax.contour(xs, ys, dem, levels=levels[index], colors=CONTOUR_INDEX, linewidths=0.8, zorder=1)
    place = []  # one label per index contour, at its rightmost vertex outside both setups' basins, so a and b (c and d) match
    free = ~geometry_mask(list(keep_out), transform=tr, invert=True, out_shape=shape)
    for segs in labelled.allsegs:
        best = None
        for seg in segs:
            for x, y in seg[::4]:
                col, row = int((x - tr.c) / tr.a), int((y - tr.f) / tr.e)
                if left < x < right - 0.04 * (right - left) and bottom < y < top and 0 <= row < shape[0] and 0 <= col < shape[1] and free[row, col]:
                    if best is None or x > best[0]:
                        best = (x, y)
        place.append(best)
    for k, best in enumerate(place):
        if best is not None:
            for text in ax.clabel(labelled, levels=[labelled.levels[k]], fontsize=6.5, fmt="%d", manual=[best], inline=True, inline_spacing=3):
                text.set_zorder(12)
    ax.imshow(np.ones(shape), cmap="gray_r", vmin=0, vmax=1.3, alpha=DIM_ALPHA, extent=extent, zorder=0.2)  # the hillshade dimmed alike inside and outside the basin
    ax.contourf(xs, ys, soft(glc & ~outside), levels=[0.5, 1.5], colors=[ICE_FILL], alpha=ICE_ALPHA, zorder=0.4)
    if debris.any():
        ax.contourf(xs, ys, soft(debris & ~outside), levels=[0.5, 1.5], colors=[BROWN], alpha=0.5, zorder=0.5)
        ax.contour(xs, ys, soft(debris & ~outside), levels=[0.5], colors=[DEBRIS_EDGE], linewidths=OUTLINE_LW, zorder=3)
    ax.contourf(xs, ys, soft(ext & ~glc, 0.45), levels=[0.5, 1.5], colors=[PINK], alpha=0.45, zorder=3)
    ax.contour(xs, ys, soft(ext & ~glc, 0.45), levels=[0.5], colors=[PINK], linewidths=OUTLINE_LW, zorder=4)
    ids = on_grid(os.path.join(project, "attributes", "glaciers", f"domain_{name}_rgi_id.tif"), like).astype(int)
    if a.glaciers:  # advance room of a cell or two, lost in the blur
        lab, n = label(ext & ~glc, structure=np.ones((3, 3)))
        for k in range(1, n + 1):
            if (lab == k).sum() <= 8:
                row, col = np.nonzero(lab == k)
                ax.plot(xs[col].mean(), ys[row].mean(), marker="s", ms=4.5, mfc=PINK, mec="black", mew=0.5, ls="none", zorder=14)
    for m in [ids == g for g in np.unique(ids[glc & ~outside])] if a.glaciers else [glc]:  # outline traced on cell edges, clipped to the basin polygon
        start = ax.contour(xs, ys, soft(m, 0.6 if a.glaciers else 1.0), levels=[0.5], linewidths=0)
        gpd.GeoSeries([LineString(seg).intersection(smooth_basin.geometry.union_all()) for seg in start.allsegs[0] if len(seg) > 1]).plot(ax=ax, color=PURPLE, linewidth=1.1 if a.glaciers else OUTLINE_LW, zorder=5)
    if a.glaciers:
        for g in np.unique(ids[glc & ~outside]):
            lab, n = label(ids == g, structure=np.ones((3, 3)))
            if n == 0:
                continue
            part = lab == np.argmax(np.bincount(lab.ravel())[1:]) + 1
            if part.sum() >= 25 and (part & ~outside).mean() > 0.5 * part.mean():
                dist = distance_transform_edt(part)
                row, col = np.unravel_index(np.argmax(dist), dist.shape)
                ax.annotate(f"{g // 100000}.{g % 100000:05d}{GLACIER_NAMES.get(int(g), '')}", (xs[col], ys[row]), fontsize=6.5, color=PURPLE, weight="bold", ha="center", va="center", zorder=15, path_effects=HALO)
    smooth_hrus.boundary.plot(ax=ax, color=GREEN, linewidth=HRU_LINE_LW, zorder=6)
    smooth_basin.boundary.plot(ax=ax, color="black", linewidth=1.8, zorder=7)
    split = os.path.join(project, "shapefiles", "catchment", f"{name}_GRUs.shp")
    if os.path.exists(split):  # the GRUs of split_grus.py, labelled by id
        grus = gpd.read_file(split).to_crs(crs)
        for edge in grus.geometry.map(chaikin).boundary:
            for part in getattr(edge, "geoms", [edge]):
                ax.plot(*part.xy, color=GRU_EDGE, lw=1.4, ls=GRU_LS, zorder=7)
        lines = []
        if a.reaches and c.get("grus"):
            from add_stream_grus import reach_parts
            lines = [reach_parts(c, k)[0] for k in range(1, len(c["grus"]) + 1)]
        from scipy.ndimage import binary_dilation
        clear = ~binary_dilation(glc | ext, iterations=max(1, int(200 / abs(tr.a))))  # 200 m from the ice and its room
        off_ice = lambda pt: clear[min(max(int((pt.y - tr.f) / tr.e), 0), shape[0] - 1), min(max(int((pt.x - tr.c) / tr.a), 0), shape[1] - 1)]
        for g in grus.itertuples():  # off the ice, its edge and the reaches where the GRU has room
            pt = gru_label_point(g.geometry, lines, ok=off_ice)
            ax.annotate(f"G{g.GRU_ID}", (pt.x, pt.y), fontsize=9, weight="bold", ha="center", zorder=19,
                        bbox=dict(boxstyle="round,pad=0.2", fc="white", alpha=0.8, lw=0))
    lat, lon = (float(v) for v in c["pour_point"].split("/"))
    gx, gy = gpd.GeoSeries([Point(lon, lat)], crs=4326).to_crs(crs).iloc[0].coords[0]
    ax.plot(gx, gy, marker="^", ms=15, mfc=RED, mec="white", mew=1.5, ls="none", zorder=13)
    if a.grids:
        from glacier_cold_state import grid_transforms
        tf, _ = grid_transforms(project, name, c["utm_epsg"])
        with nc4.Dataset(os.path.join(project, "settings", "SUMMA", "attributes_glac.nc")) as d:
            nx, ny, ids = (np.asarray(d[v][:, 0]).astype(int) for v in ("nx", "ny", "gridId"))
        for k, g in enumerate(ids):
            t = tf[int(g)]
            ax.add_patch(Rectangle((t.c, t.f + t.e * ny[k]), abs(t.a) * nx[k], abs(t.e) * ny[k], fill=False, ec=ORANGE, lw=1.2, ls="-", zorder=8))
    source = os.path.join(HERE, c["seed_from"]) if c.get("seed_from") else project  # the observations belong to the added-data domain
    if a.stations and setup == "added":  # the weather stations the added-data forcing is corrected to
        stations = os.path.join(source, "observations", "stations")
        st = pd.read_csv(os.path.join(stations, "weatherStationLocations.csv"))
        # the location list is USGS's for all its sites, the stream gauges and stations without a record among them;
        # only a station with its record in the folder (named by its elevation) forces the model
        st = st[(st["Location"] == name) & st["Elevation"].map(lambda e: os.path.isdir(os.path.join(stations, f"{int(e)}")))]
        for _, s in st.iterrows():
            px, py = gpd.GeoSeries([Point(s["Longitude"], s["Latitude"])], crs=4326).to_crs(crs).iloc[0].coords[0]
            ax.plot(px, py, marker="s", ms=7, mfc="#f1c40f", mec="black", mew=1.0, ls="none", zorder=14)
            ax.annotate(f"{int(s['Elevation'])} m", (px, py), xytext=(8, 6), textcoords="offset points", fontsize=6, zorder=14, path_effects=HALO)
        for lon, lat, fitted in used_stakes(source, c, name):  # white: winter balance fitted by the forcing correction; grey: glacier-wide balance only
            px, py = gpd.GeoSeries([Point(lon, lat)], crs=4326).to_crs(crs).iloc[0].coords[0]
            ax.plot(px, py, marker="o", ms=4.5, mfc="white" if fitted else "#555555", mec="black", mew=1.0, ls="none", zorder=15)
    if a.stations and setup == "added":  # the on-ice station of Wilson et al. (2026), which sets the glacier wind and cooling of both setups
        for site in on_ice_sites(source):
            px, py = gpd.GeoSeries([Point(site["lon"], site["lat"])], crs=4326).to_crs(crs).iloc[0].coords[0]
            ax.plot(px, py, marker="D", ms=7, mfc=SKY, mec="black", mew=1.0, ls="none", zorder=14)
            ax.annotate(f"{site['elev']} m", (px, py), xytext=(8, 6), textcoords="offset points", fontsize=6, zorder=14, path_effects=HALO)
    if a.reaches and not c.get("grus") and front_reach:
        nhd = os.path.join(front_project or project, "shapefiles", "nhd.gpkg")  # the observed ice front is the same on both setups: the added-data domain's
        if os.path.exists(nhd):
            full = gpd.read_file(nhd, layer="reach").to_crs(crs).geometry.iloc[0]
            mapped = gpd.read_file(nhd, layer="reach_mapped").to_crs(crs)
            ax.plot(*full.xy, color=NAVY, lw=2.8, ls=(0, (2.2, 0.9)), zorder=15)
            mapped.plot(ax=ax, color=NAVY, linewidth=2.8, zorder=15)
    if a.reaches and c.get("lakes") and not a.start_lakes:
        from add_stream_grus import yaml_lakes
        yaml_lakes(c).plot(ax=ax, color="#a6cee3", edgecolor=BLUE, linewidth=0.6, zorder=9)
    if a.reaches and c.get("grus"):  # the reach of each GRU (add_stream_grus.py), labelled by id; dotted off the NHD lines
        from add_stream_grus import reach_parts
        run_ = a.reach_run if setup == "added" else a.reach_run_general
        fracs = gru_reach_start(run_) if run_ else {}
        for k in range(1, len(c["grus"]) + 1):
            line, on, off = reach_parts(c, k)
            if line.is_empty:  # a GRU with no NHD stream of its name
                print(f"GRU {k}: no reach line")
                continue
            if line.geom_type == "MultiLineString":
                from shapely.ops import linemerge
                line = linemerge(line)
            if k in fracs:  # the stretch open at the run's start, up from the GRU's outlet at the line's end; the fraction is of the path up the bed
                from add_stream_grus import gru_path
                open_ = fracs[k] * gru_path(c, k).length
            else:  # no stream case: up from the outlet to the start's ice
                step = np.arange(0.0, line.length, 10.0)
                under = [glc[int((pt.y - tr.f) / tr.e), int((pt.x - tr.c) / tr.a)] for pt in (line.interpolate(line.length - d) for d in step)]
                open_ = next((d for d, u in zip(step, under) if u), line.length)
            if open_ < line.length and line.geom_type == "LineString":
                keep = substring(line, line.length - open_, line.length).buffer(1.0)
                on, off = on.intersection(keep), off.intersection(keep)
            from shapely.ops import linemerge
            if off.geom_type == "MultiLineString":
                off = linemerge(off)
            fine = off.length < 0.08 * (right - left)  # a short off-NHD stretch: a finer dash, so it reads as dashed at the basin's scale
            dash = (0, (1.0, 0.7)) if fine else (0, (2.2, 0.9))
            for geom, kw in ((on, dict(lw=a.reach_lw)), (off, dict(lw=a.reach_lw, ls=dash, dash_capstyle="butt"))):
                for part in getattr(geom, "geoms", [geom]):
                    if part.length > 0:
                        if geom is off:
                            ax.plot(*chaikin(part).xy, color="white", zorder=14.9, lw=a.reach_lw + 1.0)
                        ax.plot(*chaikin(part).xy, color=NAVY, zorder=15, **kw)
            mid = reach_label_point(line, glc | ext, tr)
            if line.length < 0.08 * (right - left):  # a short reach: its label beside it, so the line shows
                c0 = line.centroid
                mid = Point(c0.x - 0.04 * (right - left), c0.y + 0.03 * (top - bottom))
                ax.plot([mid.x, c0.x], [mid.y, c0.y], color=NAVY, lw=0.6, zorder=16)
            r_label(ax, mid.x, mid.y, k)
    if a.network and c.get("stream_network"):
        import json
        net = json.load(open(os.path.join(HERE, c["stream_network"])))
        for rid, r in net["reaches"].items():
            px, py = gpd.GeoSeries([Point(r["longitude"], r["latitude"])], crs=4326).to_crs(crs).iloc[0].coords[0]
            ax.plot(px, py, marker="o", ms=11, mfc="white", mec="#08306b", mew=1.4, ls="none", zorder=17)
            ax.annotate(f"R{rid}", (px, py), ha="center", va="center", fontsize=6, zorder=18)
        for g in net["grus"]:
            px, py = gpd.GeoSeries([Point(g["longitude"], g["latitude"])], crs=4326).to_crs(crs).iloc[0].coords[0]
            ax.plot(px, py, marker="*", ms=11, mfc="#b2df8a", mec="black", mew=0.8, ls="none", zorder=17)
            ax.annotate(f"G{g['id']}", (px, py), xytext=(6, 4), textcoords="offset points", fontsize=6, zorder=18)
    if a.reaches and a.start_lakes and (setup == "added" or a.reach_run_general):
        draw_start_lakes(ax, c, a.start_lakes)
    if a.streams:
        nhd = os.path.join(project, "shapefiles", "nhd.gpkg")
        if os.path.exists(nhd) and not a.no_nhd:
            window = gpd.GeoSeries([box(left, bottom, right, top)], crs=crs).iloc[0]
            for layer, keep, kw in (("waterbodies", (390, 436), dict(color="#a6cee3", edgecolor=BLUE, linewidth=0.6)),  # lakes, ponds, reservoirs; not NHD's ice masses
                                    ("flowlines", (460,), dict(color=BLUE, linewidth=1.4)),
                                    ("flowlines", (558,), dict(color=BLUE, linewidth=0.7, linestyle=":"))):  # artificial paths, through lakes and ice
                gdf = gpd.read_file(nhd, layer=layer).to_crs(crs).rename(columns=str.lower)
                gdf = gpd.clip(gdf[gdf["ftype"].isin(keep)], basin.geometry.union_all())  # only what is in the basin
                if len(gdf):
                    gdf.plot(ax=ax, zorder=9, **kw)
        for lake in (c.get("observations") or {}).get("lake_area", []):
            w, s0, e, n = lake["box"]
            bx = gpd.GeoSeries([box(w, s0, e, n)], crs=4326).to_crs(crs).iloc[0].bounds
            if lake["name"].endswith("reach") and not a.image_box:
                ax.add_patch(Rectangle((bx[0], bx[1]), bx[2] - bx[0], bx[3] - bx[1], fill=False, ec=ORANGE, lw=1.3, ls="--", zorder=9))
        from plot_proglacial import SCENES, epsg, window as image_window
        key = os.path.basename(config).replace(".yaml", "").replace("_general", "").replace("_grus", "")
        if (key in SCENES or (a.image_box and image_window(key))) and setup == a.setups[-1]:
            ib = gpd.GeoSeries([box(*image_window(key))], crs=epsg(key)).to_crs(crs)  # plot_proglacial.py's image
            ib.boundary.plot(ax=ax, color=YELLOW, linewidth=1.8, linestyle="--", zorder=16)
    ax.set_xlim(left, right)
    ax.set_ylim(bottom, top)
    if letter:
        ax.text(0.02, 0.98, f"({letter})", transform=ax.transAxes, ha="left", va="top", fontsize=11, fontweight="bold", zorder=20,
                bbox=dict(fc="white", ec="none", alpha=0.8, pad=1.5))
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("")
    ax.set_ylabel("")
    # scale bar and north arrow
    width = right - left
    length = 1000 if width < 9000 else 2000 if width < 30000 else 10000 if width < 150000 else 20000
    bx0, by0 = left + 0.05 * (right - left), bottom + 0.05 * (top - bottom)
    ax.add_patch(Rectangle((bx0 - 0.015 * (right - left), by0 - 0.012 * (top - bottom)), length + 0.03 * (right - left), 0.06 * (top - bottom),
                           fc="white", alpha=0.75, ec="none", zorder=11))
    ax.plot([bx0, bx0 + length], [by0, by0], color="black", lw=3, zorder=12, solid_capstyle="butt")
    ax.text(bx0 + length / 2, by0 + 0.014 * (top - bottom), f"{length // 1000} km", ha="center", fontsize=7, zorder=12)
    nx0, ny0 = right - 0.07 * (right - left), top - 0.13 * (top - bottom)
    ax.annotate("N", (nx0, ny0 + 0.09 * (top - bottom)), (nx0, ny0), ha="center", va="bottom", fontsize=8,
                arrowprops=dict(arrowstyle="-|>", color="black"), zorder=21, path_effects=HALO)


def draw_start_lakes(ax, c, case):
    """The lakes a split stream case has open from the start (its cases.yaml wetlands with an area, set from the imagery), drawn
    as the open water of the case's lake scene (cases.yaml lake_scene)."""
    import yaml
    from plot_lake_end import LAKE, LAKE_LINE, water_shape
    spec = yaml.safe_load(open(os.path.join(HERE, "cases.yaml")))[case]
    shp = water_shape(os.path.join(HERE, spec["lake_scene"]), c["utm_crs"])  # a general setup draws the added-data case's scene, the same imagery
    if shp is not None:
        gpd.GeoSeries([shp]).plot(ax=ax, color=LAKE, edgecolor=LAKE_LINE, linewidth=OUTLINE_LW, alpha=0.85, zorder=9)


def r_label(ax, x, y, k):
    """Reach k's label on a see-through disc, so what is under it shows."""
    ax.plot(x, y, marker="o", ms=13, mfc=(1, 1, 1, 0.45), mec="none", ls="none", zorder=17)
    ax.annotate(f"R{k}", (x, y), ha="center", va="center", fontsize=7, weight="bold", color=NAVY, zorder=18, path_effects=HALO)


def reach_label_point(line, ice, tr, margin=150.0):
    """The point of a reach nearest 35% along it that is at least margin m from the ice and its room, else the farthest from it."""
    from scipy.ndimage import binary_dilation
    near = binary_dilation(ice, iterations=max(1, int(margin / abs(tr.a))))
    fr = sorted(np.linspace(0.05, 0.95, 37), key=lambda f: abs(f - 0.35))
    pts = [line.interpolate(f, normalized=True) for f in fr]
    inside = lambda p: 0 <= int((p.y - tr.f) / tr.e) < near.shape[0] and 0 <= int((p.x - tr.c) / tr.a) < near.shape[1]
    clear = [p for p in pts if inside(p) and not near[int((p.y - tr.f) / tr.e), int((p.x - tr.c) / tr.a)]]
    return clear[0] if clear else pts[0]


def gru_label_point(gru, avoid, step=50.0, ok=lambda pt: True):
    """The point of a GRU farthest from its edge and from the lines in avoid (its reaches), among those ok allows if any."""
    from shapely.geometry import Point
    from shapely.ops import unary_union
    x0, y0, x1, y1 = gru.bounds
    edge = unary_union([gru.boundary] + [a for a in avoid if a is not None and not a.is_empty])
    best, far = {}, {}
    for x in np.arange(x0, x1, step):
        for y in np.arange(y0, y1, step):
            pt = Point(x, y)
            if gru.contains(pt):
                d, k = edge.distance(pt), bool(ok(pt))
                if d > far.get(k, -1.0):
                    best[k], far[k] = pt, d
    return best.get(True, best.get(False, gru.representative_point()))


def start_fan_box(config, case, run):
    """The inset box over a stream case's fan on its first day, None without one."""
    from plot_lake_end import fan_cells, inset_box, start_wetlands, wetland_areas
    crs = load_config(config)["utm_crs"]
    kind, *_ = start_wetlands(config, crs, case)
    areas = wetland_areas(run, day=0)
    if kind == "mask" or not areas or areas[0] <= 0:
        return None
    return inset_box(*fan_cells(config, crs, case, areas[0]))


def draw_start_wetlands(ax, config, case, run=None, redraw=None, box=None):
    """A stream case at the start of its run on a setup panel: its reach (as plot_lake_end.py's, at its starting length) and a
    fan at its first day's area, to scale in an inset over it (redraw(inset) draws the panel's layers there). A lake or delta
    that opens with the ice has no area at the start, so it is not drawn. Without a run, the lake's basin mask or the fan at its
    cases.yaml area."""
    from matplotlib.colors import ListedColormap
    from plot_lake_end import INSET, LAKE, LAKE_LINE, SPREAD, SPREAD_LINE, outline_cells, draw_reach, fan_cells, inset_box, reach_span, start_wetlands, wetland_areas
    crs = load_config(config)["utm_crs"]
    if run is None:
        kind, *geom = start_wetlands(config, crs, case)
        if kind == "mask":
            t, cells = geom
            ext = (t.c, t.c + t.a * cells.shape[1], t.f + t.e * cells.shape[0], t.f)
            ax.imshow(np.ma.masked_where(~cells, cells), cmap=ListedColormap([LAKE]), extent=ext, alpha=0.9, interpolation="nearest", zorder=15.5)
            outline_cells(ax, t, cells, LAKE_LINE, zorder=15.6)
        else:
            ax.add_patch(MplPolygon(np.asarray(geom[0].exterior.coords), fc=SPREAD, ec=SPREAD_LINE, lw=OUTLINE_LW, alpha=0.9, zorder=15.5))
        return None
    span = reach_span(case, run, end=False)
    draw_reach(ax, config, crs, (0.0, sum(span)), lw=2.8, zorder=15)  # on down to the gauge, under its fan
    kind, *_ = start_wetlands(config, crs, case)
    areas = wetland_areas(run, day=0)
    print(f"{case}: reach {span[1]:.0f} m at the start, its outlet {span[0]:.0f} m up from the gauge; wetlands "
          + ", ".join(f"{x:.0f}" for x in areas) + " m2 on the first day")
    if kind == "mask" or not areas or areas[0] <= 0:
        return span
    t, w = fan_cells(config, crs, case, areas[0])
    x0, y0, x1, y1 = box or inset_box(t, w)
    inset = ax.inset_axes(INSET)
    redraw(inset)
    for txt in list(inset.texts):
        txt.remove()
    inset.set_xlim(x0, x1)
    inset.set_ylim(y0, y1)
    inset.set_title("")
    draw_reach(inset, config, crs, (0.0, sum(span)), lw=2.2, zorder=15)
    ext = (t.c, t.c + t.a * w.shape[1], t.f + t.e * w.shape[0], t.f)
    inset.imshow(np.ma.masked_where(~w, w), cmap=ListedColormap([SPREAD]), extent=ext, alpha=0.9, interpolation="nearest", zorder=15.5)
    outline_cells(inset, t, w, SPREAD_LINE, zorder=15.6)
    ax.indicate_inset_zoom(inset, edgecolor="black", linewidth=0.8)
    return span


def gru_reach_start(run):
    """Each GRU's reach open fraction at the run's start state, as SUMMA's reachOpenFraction: up to its lowest reachDist cell holding ice."""
    import glob
    import netCDF4 as nc4
    from compare_glacier_change import THICK4AREA
    with nc4.Dataset(os.path.join(run + "_settings", "attributes.nc")) as d:
        dist, bed = (np.ma.filled(d[v][:].astype(float), 0.0) for v in ("reachDist", "bed_elev"))
    with nc4.Dataset(glob.glob(os.path.join(run, "state", "*restart*.nc"))[0]) as d:
        surf, debris = (np.ma.filled(d[v][:].astype(float), np.nan) for v in ("surface_elev", "debris_thick"))
    fracs = {}
    for u in range(dist.shape[-1]):
        on = dist[..., u] > 0
        if not on.any():
            continue
        ice = on & (np.nan_to_num(surf[..., u] - debris[..., u] - bed[..., u], nan=0.0) > THICK4AREA)
        top = dist[..., u][on].max()
        fracs[u + 1] = min(dist[..., u][ice].min() if ice.any() else top, top) / top
    print("reach open at the start:", {k: round(f, 3) for k, f in fracs.items()})
    return fracs


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("output", help="figure to write (.pdf or .png)")
    p.add_argument("--basins", nargs="+", default=["wolverine", "gulkana"])
    p.add_argument("--setups", nargs="+", choices=("general", "added"), default=["general", "added"])
    p.add_argument("--contour", type=float, default=100.0, help="contour interval, m")
    p.add_argument("--grids", action="store_true", help="the extent of each glacier's flow-model grid")
    p.add_argument("--stations", action="store_true", help="the USGS weather stations")
    p.add_argument("--network", action="store_true", help="the YAML's stream_network: its reaches (R) and tributary GRUs (G) at their positions")
    p.add_argument("--reaches", action="store_true", help="the NHD stream from the recent ice front to the gauge, or each GRU's reach")
    p.add_argument("--glaciers", action="store_true", help="each RGI glacier's outline apart and its id, instead of the ice's outline")
    p.add_argument("--streams", action="store_true", help="the NHD streams and lakes, and the terminus-to-gauge windows of the YAML")
    p.add_argument("--wetlands", nargs="+", default=[], metavar="BASIN:SETUP:CASE[:RUN]",
                   help="each stream case's wetlands at the start: with RUN (a rerun's folder) its reach and fan at the run's start, else its lake's basin mask or its fan")
    p.add_argument("--reach-run-general", default=None, metavar="RUN", help="the general setup's stream case run, for its reaches' start (and, with --start-lakes, its lakes)")
    p.add_argument("--reach-run", default=None, metavar="RUN",
                   help="a split stream case's rerun folder: each GRU's reach on the added-data panel as open at the run's start")
    p.add_argument("--no-nhd", action="store_true", help="with --streams: leave out the NHD streams and lakes, so only what the model has is drawn")
    p.add_argument("--image-box", action="store_true", help="with --streams: plot_proglacial.py's image area (yellow) in place of the terminus-to-gauge windows")
    p.add_argument("--start-lakes", metavar="CASE", help="with --reaches: a split stream case's lakes open at the start (cases.yaml wetland with an area), on the added-data panel")
    p.add_argument("--reach-lw", type=float, default=2.8, help="with --reaches: the GRU reaches' line width")
    p.add_argument("--split", action="store_true", help="the setups in their GRUs (<basin>_grus.yaml, <basin>_general_grus.yaml) where there are")
    a = p.parse_args()
    fig, axes = plt.subplots(len(a.basins), len(a.setups), figsize=(max(4.6 * len(a.setups), 6.6), 5.6 * len(a.basins)), squeeze=False)
    from plot_proglacial import SCENES
    used = []
    from plot_lake_end import union_box
    boxes = {}  # each glacier's start fans share one inset box
    for w in a.wetlands:
        basin, setup, case, *run = w.split(":", 3)
        if run:
            cfg = os.path.join(HERE, "domains", f"{basin}{'_general' if setup == 'general' else ''}.yaml")
            boxes.setdefault(basin, []).append(start_fan_box(cfg, case, os.path.join(HERE, run[0])))
    boxes = {b: union_box(v) for b, v in boxes.items()}
    for i, basin in enumerate(a.basins):
        configs = {st: os.path.join(HERE, "domains", f"{basin}{'_general' if st == 'general' else ''}.yaml") for st in ("general", "added")}
        if a.split and os.path.exists(os.path.join(HERE, "domains", f"{basin}_grus.yaml")):
            configs["added"] = os.path.join(HERE, "domains", f"{basin}_grus.yaml")
        if a.split and os.path.exists(os.path.join(HERE, "domains", f"{basin}_general_grus.yaml")):
            configs["general"] = os.path.join(HERE, "domains", f"{basin}_general_grus.yaml")
        configs = {st: cfg for st, cfg in configs.items() if os.path.exists(cfg)}  # a basin without glaciers has one setup
        keep_out = [g for st, cfg in configs.items() for g in gpd.read_file(glob.glob(os.path.join(load_config(cfg)["project_dir"], "shapefiles", "river_basins", "*.shp"))[0]).to_crs(32606).geometry]
        for j, setup in enumerate(a.setups):
            config = configs[setup]
            used.append(config)
            keep_crs = load_config(config)["utm_crs"]
            cases = [w.split(":", 3)[2:] for w in a.wetlands if w.split(":")[:2] == [basin, setup]]
            started = any(len(cs) > 1 for cs in cases)  # the case's own reach at the start replaces the path to the recent front
            args = (config, a, setup, [g for g in gpd.GeoSeries(keep_out, crs=32606).to_crs(keep_crs)])
            front = load_config(configs["added"])["project_dir"] if "added" in configs else None
            panel(axes[i, j], *args, "abcdefgh"[i * len(a.setups) + j] if axes.size > 1 else "", front, front_reach=not started)
            kind = "general setup" if setup == "general" else "added-data setup" if "general" in configs else "setup"
            for case, *run in cases:
                draw_start_wetlands(axes[i, j], config, case, os.path.join(HERE, run[0]) if run else None,
                                    lambda inset: panel(inset, *args, "", front, front_reach=False), boxes.get(basin))
            axes[i, j].set_title(f"{basin.replace('_', ' ').title()}" + (f", {kind}" if kind != "setup" else ""), fontsize=10)
    confs = [load_config(cfg) for cfg in used]
    glaciers = [c for c in confs if c.get("main_glacier") or c["domain"] in ("Wolverine", "Gulkana")]
    grus = any(c.get("grus") for c in confs)
    debris = False
    for c in glaciers:
        kind, modelled = (rasterio.open(os.path.join(c["project_dir"], "attributes", "glaciers", f"domain_{c['domain']}_{r}.tif")).read(1) for r in ("domain_type", "rgi_id_extend"))
        debris |= bool(((kind == 4) & (modelled > 0)).any())
    stakes = [p for c in confs for p in used_stakes(os.path.join(HERE, c["seed_from"]) if c.get("seed_from") else c["project_dir"], c, c["domain"])]
    stakes_low = any(not fitted for _, _, fitted in stakes)
    boxes = any(l["name"].endswith("reach") for c in confs for l in (c.get("observations") or {}).get("lake_area", []))
    handles = [Line2D([], [], color=CONTOUR, lw=0.5, label=f"{a.contour:g} m contours (labelled every {5 * a.contour:g} m)")]
    if glaciers:
        handles.append(Patch(fc=ICE_FILL, ec=PURPLE, lw=OUTLINE_LW, label="glacier at the start"))
        if debris:
            handles.append(Patch(fc=BROWN, ec=DEBRIS_EDGE, alpha=0.6, label="debris-covered ice"))
        handles.append(Patch(fc=PINK, ec=PINK, lw=OUTLINE_LW, alpha=0.5, label="room to advance"))
        if a.glaciers:
            handles.append(Line2D([], [], marker="s", ls="none", ms=4.5, mfc=PINK, mec="black", mew=0.5, label="room of a cell or two (enlarged)"))
    handles.append(Line2D([], [], color="black", lw=1.8, label="basin"))
    if grus:
        handles.append(Line2D([], [], color=GRU_EDGE, lw=1.4, ls=GRU_LS, label="GRUs (G)"))
    handles += [Line2D([], [], color=GREEN, lw=HRU_LINE_LW * 2, label="HRUs"), Line2D([], [], marker="^", ls="none", mfc=RED, mec="white", ms=8, label="gauge")]
    if a.grids:
        handles.append(Line2D([], [], color=ORANGE, lw=1.2, label="flow-model grid"))
    if a.stations and setup == "added":  # the stations belong to the added-data setup
        handles.append(Line2D([], [], marker="s", ls="none", mfc="#f1c40f", mec="black", ms=6, label="weather station"))
        if stakes:
            handles.append(Line2D([], [], marker="o", ls="none", mfc="white", mec="black", ms=4.5, label="mass-balance stake"))
        if stakes_low:
            handles.append(Line2D([], [], marker="o", ls="none", mfc="#555555", mec="black", ms=4.5, label=f"stake below {STAKE_MIN_ELEV:,.0f} m"))
    if a.stations and any(on_ice_sites(c["project_dir"]) for c in confs):
        handles.append(Line2D([], [], marker="D", ls="none", mfc=SKY, mec="black", ms=6, label="on-ice weather station"))
    if a.reaches:
        started = any(len(w.split(":")) > 3 for w in a.wetlands)
        handles.append(Line2D([], [], color=NAVY, lw=a.reach_lw, label="stream reach (R) of each GRU" if grus and not any(not c.get("grus") for c in confs)
                              else ("reach at the start" if started else "stream, ice front to gauge") + (", or reach (R) of each GRU" if grus else "")))
        handles.append(Line2D([], [], color=NAVY, lw=a.reach_lw, ls=(0, (2.2, 0.9)), dash_capstyle="butt", label="reach not on NHD"))
    if a.network:
        handles += [Line2D([], [], marker="o", ls="none", mfc="white", mec="#08306b", ms=9, label="network reach (R)"),
                    Line2D([], [], marker="*", ls="none", mfc="#b2df8a", mec="black", ms=11, label="tributary GRU (G)")]
    if a.streams:
        if not a.no_nhd:
            handles += [Line2D([], [], color=BLUE, lw=1.4, label="stream (NHD; dotted: through lakes and ice)"), Patch(fc="#a6cee3", ec=BLUE, label="lake (NHD)")]
        if boxes and not a.image_box:
            handles.append(Line2D([], [], color=ORANGE, lw=1.3, ls="--", label="terminus-to-gauge window"))
        if any(b in a.basins for b in SCENES) or a.image_box:
            handles.append(Line2D([], [], color=YELLOW, lw=1.8, ls="--", label="area of the proglacial image"))
    if a.start_lakes:
        from plot_lake_end import LAKE, LAKE_LINE
        handles.append(Patch(fc=LAKE, ec=LAKE_LINE, lw=OUTLINE_LW, alpha=0.85, label="lake at the start"))
    if a.wetlands:
        from plot_lake_end import LAKE, LAKE_LINE, SPREAD, SPREAD_LINE
        if any(len(w.split(":")) > 3 for w in a.wetlands):  # the lakes and deltas open with the ice, so only a fan has area at the start
            handles.append(Patch(fc=SPREAD, ec=SPREAD_LINE, lw=OUTLINE_LW, alpha=0.9, label="fan at the start"))
        else:
            handles += [Patch(fc=LAKE, ec=LAKE_LINE, lw=OUTLINE_LW, alpha=0.9, label="lake basin, where the lake and delta open"),
                        Patch(fc=SPREAD, ec=SPREAD_LINE, lw=OUTLINE_LW, alpha=0.9, label="fan")]
    fig.tight_layout(rect=(0, 0.07, 1, 1), h_pad=3.0)
    legend_below(fig, axes, handles, min(len(handles), 3 if len(a.setups) == 1 else 4))
    os.makedirs(os.path.dirname(os.path.abspath(a.output)), exist_ok=True)
    fig.savefig(a.output, dpi=250, bbox_inches="tight", pad_inches=0.05)
    print("wrote", a.output)


if __name__ == "__main__":
    main()
