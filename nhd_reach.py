#!/usr/bin/env python3
"""A glacier's ice front, the stream path from it to the gauge, and its length, for the plots and the stream HRU.

The ice front (`terminus` layer of shapefiles/nhd.gpkg) is found from the ArcticDEM strips (the YAML's small_meltout dems, else terminus_strips):
inside the start outline of the domain's largest glacier, the cell nearest the gauge in a patch of at least --min-cells cells that is still ice at the end
of the strips: its surface (median of the strips from 2019) stands more than --thickness m above the bed and is still lowering (a trend since
2014 below --lowering m yr-1). Ice that melted out during the record also lowered, but its surface has reached the bed.
The YAML's `terminus` [lon, lat] overrides it, and it is checked against the NHD and the late imagery in the plots.

The path (`reach` layer, the polyline from the front to the gauge; `reach_mapped`, the part NHD maps) is the shortest one along the NHD
flowlines (acquire_nhd.py) between the vertices nearest the front and the gauge, with the unmapped stretches at both ends joined straight.
Its length is printed beside the model reach (stream: length in cases.yaml), which should agree. NHD has no channel width; that has to come
from imagery or the gauge's field measurements.

`reach_bed` continues the path up the bed under the ice: from the front, the main stem of the bed's flow network (pysheds on the bed DEM,
as glacier_extend.py) climbed by the upstream cell of most accumulation until it drains fewer than --stem-cells cells, at the glacier's head.
A growing reach (reach_dist.py) runs on the two joined (stream_path), so it lengthens as the glacier leaves the bed and shortens as it
advances. --bed-only writes reach_bed alone, keeping the path below the front.

    ./nhd_reach.py domains/wolverine.yaml
"""

import argparse
import glob
import os

import geopandas as gpd
import networkx as nx
import numpy as np
import rasterio
import yaml
from scipy import ndimage
from shapely.geometry import LineString, Point
from shapely.ops import substring

from domain_config import load_config
from glacier_rasters import height_trend, strip_heights

HERE = os.path.dirname(os.path.abspath(__file__))


def strips_of(c):
    path = (c.get("small_meltout") or {}).get("dems") or c.get("terminus_strips")
    return sorted(glob.glob(os.path.join(HERE, path, "*.tif"))) if path else []


def terminus(c, crs, lowering=-0.3, min_cells=20, thickness=5.0):
    """The ice front as a point in crs, and how it was found."""
    project, name = c["project_dir"], c["domain"]
    if c.get("terminus"):
        return gpd.GeoSeries([Point(*c["terminus"])], crs=4326).to_crs(crs).iloc[0], "YAML terminus"
    with rasterio.open(os.path.join(project, "attributes", "glaciers", f"domain_{name}_rgi_id.tif")) as r:
        gid = r.read(1)
    with rasterio.open(os.path.join(project, "attributes", "elevation", "dem", f"domain_{name}_bedrock_elv.tif")) as r:
        bed = r.read(1).astype(float)
    with rasterio.open(os.path.join(project, "attributes", "elevation", "dem", f"domain_{name}_glacier_elv.tif")) as r:
        elev, tr = r.read(1).astype(float), r.transform
        ids, counts = np.unique(gid[gid > 0], return_counts=True)
        main = gid == ids[np.argmax(counts)]
        paths = strips_of(c)
        how = "cell of the start outline nearest the gauge"
        keep = main
        if paths:
            years, heights = strip_heights(elev, gid > 0, r, paths)
            if len(years):
                with np.errstate(all="ignore"):
                    late = np.nanmedian(heights[years >= 2019], axis=0)
                active = main & (height_trend(years, heights) < lowering) & (late - bed > thickness)
                label, n = ndimage.label(active, structure=np.ones((3, 3)))
                big = [k for k in range(1, n + 1) if (label == k).sum() >= min_cells]
                if big:
                    keep = np.isin(label, big)
                    how = f"cell nearest the gauge that is still ice and lowering in {len(years)} strips"
    lat, lon = (float(v) for v in c["pour_point"].split("/"))
    rows, cols = np.nonzero(keep)
    xs, ys = tr * (cols + 0.5, rows + 0.5)
    k = np.argmin(((np.array(xs) - lon) * np.cos(np.radians(lat))) ** 2 + (np.array(ys) - lat) ** 2)
    x, y = xs[k], ys[k]
    return gpd.GeoSeries([Point(x, y)], crs=4326).to_crs(crs).iloc[0], how


def bed_stem(c, crs, top, stem_cells=3):
    """The bed's main stem from the cell of most accumulation within 4 cells of `top` (a point in `crs`) up to where it drains fewer than
    `stem_cells` cells, as a line from its head down to `top`."""
    import rasterio.transform
    from pyproj import Transformer
    from glacier_extend import NEXT_CELL, delineate
    bed = os.path.join(c["project_dir"], "attributes", "elevation", "dem", f"domain_{c['domain']}_bedrock_elv.tif")
    lat, lon = (float(v) for v in c["pour_point"].split("/"))
    streams = None
    if c.get("burn_streams"):
        with rasterio.open(bed) as src:
            streams = gpd.read_file(os.path.join(c["project_dir"], "shapefiles", "nhd.gpkg"), layer="flowlines").to_crs(src.crs).geometry
    grid, _, fdir, acc, catch = delineate(bed, lat, lon, streams=streams, burn=float(c.get("burn_streams", 0.0)))
    fdir, acc, catch = np.asarray(fdir), np.asarray(acc), np.asarray(catch, bool)
    to_bed, to_utm = (Transformer.from_crs(a, b, always_xy=True) for a, b in ((crs, grid.crs.srs), (grid.crs.srs, crs)))
    r0, c0 = rasterio.transform.rowcol(grid.affine, *to_bed.transform(top.x, top.y))
    near = [(r, k) for r in range(r0 - 4, r0 + 5) for k in range(c0 - 4, c0 + 5)
            if 0 <= r < acc.shape[0] and 0 <= k < acc.shape[1] and catch[r, k]]
    cur = max(near, key=lambda rk: acc[rk])
    cells = [cur]
    while True:
        up = [(cur[0] + dr, cur[1] + dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0)
              and 0 <= cur[0] + dr < acc.shape[0] and 0 <= cur[1] + dc < acc.shape[1] and catch[cur[0] + dr, cur[1] + dc]
              and NEXT_CELL.get(int(fdir[cur[0] + dr, cur[1] + dc])) == (-dc, -dr)]
        if not up:
            break
        cur = max(up, key=lambda rk: acc[rk])
        if acc[cur] < stem_cells:
            break
        cells.append(cur)
    xy = [to_utm.transform(*rasterio.transform.xy(grid.affine, r, k)) for r, k in cells]
    first = int(np.argmin([np.hypot(x - top.x, y - top.y) for x, y in xy]))  # the stem joins the front at its nearest cell, no hook
    return LineString(xy[first:][::-1] + [(top.x, top.y)])


def stream_path(project_dir, crs):
    """The domain's stream path, from the head of reach_bed (when written) through the front to the gauge, in `crs`."""
    nhd = os.path.join(project_dir, "shapefiles", "nhd.gpkg")
    path = gpd.read_file(nhd, layer="reach").to_crs(crs).geometry.iloc[0]
    import fiona
    if "reach_bed" not in fiona.listlayers(nhd):
        return path
    stem = gpd.read_file(nhd, layer="reach_bed").to_crs(crs).geometry.iloc[0]
    return LineString(list(stem.coords)[:-1] + list(path.coords))


def model_reach_length(c):
    """The stream length (m) the model's cases give this domain's reach, or None."""
    with open(os.path.join(HERE, "cases.yaml")) as f:
        cases = yaml.safe_load(f)
    name = c["domain"].lower()
    plain = lambda d: d.replace("_general", "").replace("_", "")
    parts = [p for v in cases.values() for p in [v] + v.get("merge", [])]
    found = [p["stream"]["length"] for p in parts if isinstance(p.get("stream"), dict) and "length" in p["stream"] and plain(p.get("domain", "")) == name]
    return max(found) if found else None


def cut_from_gauge(line, length):
    """The part of the polyline `line` (front to gauge) within `length` m of the gauge; beyond the front it is continued straight."""
    rev = LineString(list(line.coords)[::-1])
    if length <= rev.length:
        return substring(rev, 0, length)
    xy = list(rev.coords)
    a, b = np.array(xy[-2]), np.array(xy[-1])
    d = (b - a) / np.hypot(*(b - a))
    return LineString(xy + [tuple(b + d * (length - rev.length))])


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("config", help="domain YAML in domains/")
    p.add_argument("--lowering", type=float, default=-0.3, help="surface trend (m yr-1) below which ice is taken as still lowering")
    p.add_argument("--thickness", type=float, default=5.0, help="m the late surface stands above the bed for the cell to be ice")
    p.add_argument("--min-cells", type=int, default=20, help="cells of a lowering patch for it to count")
    p.add_argument("--stem-cells", type=int, default=3, help="bed cells the stem's head still drains")
    p.add_argument("--bed-only", action="store_true", help="write reach_bed alone, from the front of the existing reach")
    a = p.parse_args()
    c = load_config(a.config)
    project, name, crs = c["project_dir"], c["domain"], c["utm_crs"]
    nhd = os.path.join(project, "shapefiles", "nhd.gpkg")
    if a.bed_only:
        front = Point(gpd.read_file(nhd, layer="reach").to_crs(crs).geometry.iloc[0].coords[0])
        stem = bed_stem(c, crs, front, a.stem_cells)
        gpd.GeoDataFrame({"length_m": [stem.length]}, geometry=[stem], crs=crs).to_file(nhd, layer="reach_bed", driver="GPKG")
        print(f"{name}: bed stem {stem.length:.0f} m up from the front")
        return
    lines = gpd.read_file(nhd, layer="flowlines").to_crs(crs).rename(columns=str.lower)
    lines = lines[lines["ftype"].isin((460, 558))]
    graph = nx.Graph()
    for geom in lines.geometry:
        for part in getattr(geom, "geoms", [geom]):
            xy = list(part.coords)
            for u, v in zip(xy[:-1], xy[1:]):
                graph.add_edge((round(u[0], 1), round(u[1], 1)), (round(v[0], 1), round(v[1], 1)), weight=float(np.hypot(v[0] - u[0], v[1] - u[1])))
    nodes = np.array(list(graph.nodes))
    lat, lon = (float(v) for v in c["pour_point"].split("/"))
    gauge = gpd.GeoSeries([Point(lon, lat)], crs=4326).to_crs(crs).iloc[0]
    top, how = terminus(c, crs, a.lowering, a.min_cells, a.thickness)
    near = lambda pt: tuple(nodes[np.argmin(np.hypot(nodes[:, 0] - pt.x, nodes[:, 1] - pt.y))])
    start, end = near(top), near(gauge)
    path = nx.shortest_path(graph, start, end, weight="weight")
    mapped = nx.shortest_path_length(graph, start, end, weight="weight")
    gaps = (float(np.hypot(start[0] - top.x, start[1] - top.y)), float(np.hypot(end[0] - gauge.x, end[1] - gauge.y)))
    full = LineString([(top.x, top.y)] + path + [(gauge.x, gauge.y)])
    gpd.GeoDataFrame({"length_m": [full.length], "mapped_m": [mapped], "gap_top_m": [gaps[0]], "gap_gauge_m": [gaps[1]],
                      "straight_m": [float(top.distance(gauge))]}, geometry=[full], crs=crs).to_file(nhd, layer="reach", driver="GPKG")
    gpd.GeoDataFrame({"length_m": [mapped]}, geometry=[LineString(path)], crs=crs).to_file(nhd, layer="reach_mapped", driver="GPKG")
    gpd.GeoDataFrame({"how": [how]}, geometry=[top], crs=crs).to_file(nhd, layer="terminus", driver="GPKG")
    stem = bed_stem(c, crs, top, a.stem_cells)
    gpd.GeoDataFrame({"length_m": [stem.length]}, geometry=[stem], crs=crs).to_file(nhd, layer="reach_bed", driver="GPKG")
    print(f"{name}: bed stem {stem.length:.0f} m up from the front")
    print(f"{name}: ice front by {how}; stream path to the gauge {full.length:.0f} m (NHD maps {mapped:.0f} m, {gaps[0]:.0f} m unmapped at the "
          f"front and {gaps[1]:.0f} m at the gauge; {top.distance(gauge):.0f} m straight); model reach {model_reach_length(c)} m")


if __name__ == "__main__":
    main()
