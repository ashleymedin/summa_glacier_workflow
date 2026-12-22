#!/usr/bin/env python3
"""Give each GRU of a domain split by split_grus.py a stream HRU and its own reach of a mizuRoute network.

Each GRU's reach is its YAML `grus:` entry's NHD `stream` inside the GRU, or, when the GRU holds a glacier of ice_reach_km2 (10) or
more that the stream misses and the stream does not come in from an upstream GRU, the 3DHP path from the largest one's front down to the GRU's outlet: length (m), slope (the fall over the length, on the
geographic surface DEM), mean elevation and mid-point; its width is wscale x sqrt(upstream area), as mizuRoute makes it, and it
drains to the reach of the GRU named by the entry's `to` (0: the outlet). The stream HRU of a GRU takes its lowest land HRU's
parameters, soil and forcing (add_stream_hru.py --gru, once per GRU, in turn). Writes <output>/summa_inputs/{attributes,
coldState,trialParams}.nc and forcingFileList.txt, the forcing months to <output>/forcing and <output>/topology.nc.

    ./add_stream_grus.py domains/slate_creek.yaml <settings> <forcing> <output> --first-month 2004-10 --last-month 2026-07

With --grow (cases.yaml `grow: true`) each glacier GRU's reach length runs on up its bed stem, written once by
    python -c "from domain_config import load_config; import add_stream_grus as A; A.write_bed_stems(load_config('domains/lemon_creek_grus.yaml'))"
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile

import geopandas as gpd
import numpy as np
import rasterio
from netCDF4 import Dataset
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import linemerge, substring, unary_union

from domain_config import load_config

HERE = os.path.dirname(os.path.abspath(__file__))
ICE_REACH_KM2 = 10.0  # a GRU holding a glacier this large starts its reach at its front (YAML ice_reach_km2)


def trace(c, r):
    """The line through `points` (lon, lat), on along the NHD flowlines from their nearest point to `to`, less the water bodies it
    crosses where `lakes: false`."""
    nhd = os.path.join(c["project_dir"], "shapefiles", "nhd.gpkg")
    xy = lambda p: gpd.GeoSeries([Point(*p)], crs=4326).to_crs(c["utm_crs"]).iloc[0]
    flow = gpd.read_file(nhd, layer="flowlines").to_crs(c["utm_crs"]).explode(index_parts=False).geometry
    flow = [LineString([q[:2] for q in g.coords]) for g in flow]
    start, end = xy(r["points"][-1]), xy(r["to"])
    last = min(flow, key=lambda g: g.distance(end))
    end = last.interpolate(last.project(end))
    line = min(flow, key=lambda g: g.distance(start))
    path = [(p.x, p.y) for p in map(xy, r["points"])]
    d = line.project(start)
    while True:
        stop = line.project(end) if line.distance(end) < 1 else line.length
        path += [line.interpolate(d).coords[0]] + [q for q in line.coords if d < line.project(Point(q)) < stop] + [line.interpolate(stop).coords[0]]
        if line.distance(end) < 1:
            break
        tail = Point(line.coords[-1])
        line = min((g for g in flow if Point(g.coords[0]).distance(tail) < 1), key=lambda g: g.length, default=None)
        if line is None:
            raise SystemExit(f"the NHD flowlines end before {r['to']}")
        d = 0.0
    out = LineString(path)
    if r.get("lakes") is not False:
        return out
    water = gpd.read_file(nhd, layer="waterbodies").to_crs(c["utm_crs"]).geometry
    water = water[water.area < 1e6]  # not the icefield's ice masses
    return out.difference(unary_union(list(water) + list(yaml_lakes(c))))


def yaml_lakes(c):
    """The YAML's `lakes:`, outlines (lon, lat) of water the NHD lacks, in the domain's UTM."""
    return gpd.GeoSeries([Polygon(q) for q in c.get("lakes", [])], crs=4326).to_crs(c["utm_crs"])


def gru_line(c, k):
    """The reach of GRU k in the domain's UTM: its NHD stream inside the GRU."""
    project, name, crs = c["project_dir"], c["domain"], c["utm_crs"]
    r = c["grus"][k - 1].get("reach")
    if r:  # points of the stream above NHD's (`points`), then NHD's flowlines downstream from the last of them to `to`
        return trace(c, r)
    gru = gpd.read_file(os.path.join(project, "shapefiles", "catchment", f"{name}_GRUs.shp")).to_crs(crs).set_index("GRU_ID").loc[k].geometry
    flow = gpd.read_file(os.path.join(project, "shapefiles", "nhd.gpkg"), layer="flowlines").to_crs(crs)
    line = unary_union(flow[flow.gnis_name == c["grus"][k - 1]["stream"]].geometry).intersection(gru)
    line = linemerge(line) if line.geom_type == "MultiLineString" else line
    if not passes_through(c, k):
        big = largest_glacier(c, gru)
        if big is not None and big.area >= c.get("ice_reach_km2", ICE_REACH_KM2) * 1e6 and line.distance(big) > 50.0:
            return from_front(c, k, big)
    if c["grus"][k - 1].get("from_ice") and line.geom_type == "LineString":
        line = up_to_ice(c, line, gru)
    return line


def start_ice(c):
    """The glaciers at the start (domain types 2-4 of the domain's raster) as polygons in the domain's UTM."""
    from rasterio.features import shapes
    from shapely.geometry import shape
    with rasterio.open(os.path.join(c["project_dir"], "attributes", "glaciers", f"domain_{c['domain']}_domain_type.tif")) as r:
        t = r.read(1)
        ice = ((t >= 2) & (t <= 4)).astype(np.uint8)
        polys = [shape(g) for g, v in shapes(ice, mask=ice.astype(bool), transform=r.transform) if v == 1]
        return gpd.GeoSeries(polys, crs=r.crs).to_crs(c["utm_crs"]).union_all()


def passes_through(c, k):
    """Whether GRU k's named stream comes in from a GRU draining to it, so its reach carries the main stem."""
    return any(int(g.get("to", 0)) == k and g.get("stream") == c["grus"][k - 1]["stream"] for g in c["grus"])


def largest_glacier(c, gru):
    """The largest glacier at the start inside the GRU (polygon, domain UTM), or None."""
    ice = start_ice(c).intersection(gru)
    if ice.is_empty:
        return None
    return max((q for q in getattr(ice, "geoms", [ice]) if q.geom_type == "Polygon"), key=lambda q: q.area, default=None)


def glacier_front(c, glacier, n=400):
    """The lowest point of a glacier's outline on the domain's geographic surface DEM."""
    with rasterio.open(os.path.join(c["project_dir"], "attributes", "elevation", "dem", f"domain_{c['domain']}_elv.tif")) as dem:
        pts = [glacier.exterior.interpolate(f, normalized=True) for f in np.linspace(0, 1, n, endpoint=False)]
        ll = gpd.GeoSeries(pts, crs=c["utm_crs"]).to_crs(dem.crs)
        z = np.array([v[0] for v in dem.sample([(q.x, q.y) for q in ll])], float)
    z[(z <= 0) | ~np.isfinite(z)] = np.inf
    return pts[int(np.argmin(z))]


def from_front(c, k, glacier, step_max=2000, reach_m=1500.0):
    """GRU k's reach from the glacier's front down the 3DHP lines (each line's dnhydrosequence) to the GRU's outlet: where the path
    enters the GRU of `to`, or for the last GRU the gauge; straight from the front to the nearest line when it starts off it."""
    crs = c["utm_crs"]
    fl = gpd.read_file(os.path.join(c["project_dir"], "shapefiles", "3dhp.gpkg"), layer="flowlines").to_crs(crs)
    grus = gpd.read_file(os.path.join(c["project_dir"], "shapefiles", "catchment", f"{c['domain']}_GRUs.shp")).to_crs(crs).set_index("GRU_ID")
    to = int(c["grus"][k - 1].get("to", 0))
    lat, lon = (float(v) for v in c["pour_point"].split("/"))
    gauge = gpd.GeoSeries([Point(lon, lat)], crs=4326).to_crs(crs).iloc[0]
    front = glacier_front(c, glacier)
    near = fl[fl.distance(front) < reach_m]
    if near.empty:
        raise SystemExit(f"GRU {k}: no 3DHP line within {reach_m:.0f} m of its glacier's front")
    cur = near.loc[near.distance(front).idxmin()]
    seg = linemerge(cur.geometry) if cur.geometry.geom_type == "MultiLineString" else cur.geometry
    coords = [front.coords[0]] + [q[:2] for q in seg.coords if seg.project(Point(q)) > seg.project(front)]
    for _ in range(step_max):
        path = LineString(coords)
        if to and path.intersects(grus.loc[to].geometry.buffer(-1.0)):
            hit = path.intersection(grus.loc[to].geometry.buffer(-1.0))
            return substring(path, 0.0, min(path.project(q) for q in [Point(xy) for g in getattr(hit, "geoms", [hit]) for xy in g.coords]))
        if not to and path.distance(gauge) < 50.0:
            return substring(path, 0.0, path.project(gauge))
        dn = fl[fl.hydrosequence == cur.dnhydrosequence]
        if dn.empty:
            raise SystemExit(f"GRU {k}: the 3DHP lines end before its outlet")
        cur = dn.iloc[0]
        seg = linemerge(cur.geometry) if cur.geometry.geom_type == "MultiLineString" else cur.geometry
        coords += [q[:2] for q in seg.coords][1:]
    raise SystemExit(f"GRU {k}: no outlet within {step_max} 3DHP lines")


def up_to_ice(c, line, gru, step_max=200):
    """A GRU's reach extended from its head up the 3DHP main path (each line's uphydrosequence) to the starting ice, inside the GRU;
    where the lines stop short, straight on to the nearest ice. Needs shapefiles/3dhp.gpkg (acquire_nhd.py --source 3dhp)."""
    from shapely.ops import nearest_points
    ice = start_ice(c).intersection(gru)
    if ice.is_empty or line.intersects(ice):
        return line
    fl = gpd.read_file(os.path.join(c["project_dir"], "shapefiles", "3dhp.gpkg"), layer="flowlines").to_crs(c["utm_crs"])
    head = Point(line.coords[0])
    touching = fl[fl.distance(head) < 5]
    cur = touching.loc[touching.arbolatesum.idxmax()] if len(touching) else None
    above = []  # coordinates from the new head down to the old one
    for _ in range(step_max):
        if cur is None:
            break
        up = fl[fl.hydrosequence == cur.uphydrosequence]
        if up.empty:
            break
        seg = up.iloc[0].geometry
        seg = seg if seg.geom_type == "LineString" else linemerge(seg)
        if not seg.intersects(gru):
            break
        if seg.intersects(ice):  # from its downstream end up to where it meets the ice
            hit = seg.intersection(ice)
            d = max(seg.project(q) for q in (getattr(hit, "geoms", [hit])) for q in [q.representative_point()])
            pts = [p for p in seg.coords if seg.project(Point(p)) >= d]
            above = pts + above
            break
        above = list(seg.coords) + above
        cur = up.iloc[0]
    new = LineString(above + list(line.coords)) if len(above) > 1 else line
    top = Point(new.coords[0])
    if not new.intersects(ice):  # the lines stop short of the ice: straight on to it
        a, _ = nearest_points(ice, top)
        new = LineString([a.coords[0]] + list(new.coords))
    return new


def bed_layer(k):
    return f"reach_bed_gru{k}"


def write_bed_stems(c, stem_cells=3):
    """nhd.gpkg layer reach_bed_gru<k> for each GRU with glaciers and reach points, or whose named stream gave way to its largest
    glacier's front (gru_line): the bed's main stem from the reach's top (the start front) up to the glacier's head (nhd_reach.bed_stem), the part inside the GRU that joins the front."""
    import fiona
    from nhd_reach import bed_stem
    nhd, crs = os.path.join(c["project_dir"], "shapefiles", "nhd.gpkg"), c["utm_crs"]
    grus = gpd.read_file(os.path.join(c["project_dir"], "shapefiles", "catchment", f"{c['domain']}_GRUs.shp")).to_crs(crs).set_index("GRU_ID")
    for k, g in enumerate(c["grus"], start=1):
        if bed_layer(k) in fiona.listlayers(nhd):
            fiona.remove(nhd, layer=bed_layer(k))
        if g.get("glaciers") and g.get("reach"):
            top = gpd.GeoSeries([Point(*g["reach"]["points"][0])], crs=4326).to_crs(crs).iloc[0]
        elif not g.get("reach") and not passes_through(c, k):
            line, big = gru_line(c, k), largest_glacier(c, grus.loc[k].geometry)
            if big is None or big.area < c.get("ice_reach_km2", ICE_REACH_KM2) * 1e6 or line.geom_type != "LineString" \
                    or Point(line.coords[0]).distance(big) > 50.0:
                continue
            top = Point(line.coords[0])
        else:
            continue
        stem = bed_stem(c, crs, top, stem_cells).intersection(grus.loc[k].geometry.buffer(1.0))
        if stem.geom_type == "MultiLineString":  # the piece that reaches the front
            stem = min(stem.geoms, key=lambda q: Point(q.coords[-1]).distance(top))
        if stem.is_empty or stem.length < 1.0:
            continue
        stem = LineString(list(stem.coords)[:-1] + [(top.x, top.y)])
        gpd.GeoDataFrame({"gru": [k]}, geometry=[stem], crs=crs).to_file(nhd, layer=bed_layer(k), driver="GPKG")
        print(f"GRU {k}: bed stem {stem.length:.0f} m above the reach's top")


def bed_stem_of(c, k):
    """GRU k's reach_bed_gru<k> line (head down to the reach's top) in the domain's UTM, or None when not written."""
    import fiona
    nhd = os.path.join(c["project_dir"], "shapefiles", "nhd.gpkg")
    if bed_layer(k) not in fiona.listlayers(nhd):
        return None
    return gpd.read_file(nhd, layer=bed_layer(k)).to_crs(c["utm_crs"]).geometry.iloc[0]


def gru_path(c, k):
    """GRU k's whole path, its bed stem (when written) then its reach with the water bodies kept, from the head down."""
    line = gru_line({**c, "grus": [{**q, "reach": {**q["reach"], "lakes": True}} if q.get("reach") else q for q in c["grus"]]}, k)
    stem = bed_stem_of(c, k)
    return line if stem is None else LineString(list(stem.coords)[:-1] + list(line.coords))


def reach_parts(c, k, tol=10.0):
    """The reach of GRU k, and its parts within tol m of the NHD flowlines and off them."""
    line = gru_line(c, k)
    near = gpd.read_file(os.path.join(c["project_dir"], "shapefiles", "nhd.gpkg"), layer="flowlines").to_crs(c["utm_crs"]).geometry.buffer(tol).union_all()
    return line, line.intersection(near), line.difference(near)


def reaches(c, wscale, grow=False):
    """{gru: dict(length, slope, elevation, latitude, longitude, down, width, donor)} from the GRUs, NHD and the surface DEM; with
    grow the length takes in the bed stem above the start front, the slope and elevation stay the reach's below it."""
    project, name = c["project_dir"], c["domain"]
    crs = c["utm_crs"]
    hrus = gpd.read_file(os.path.join(project, "shapefiles", "catchment", f"{name}_HRUs_elevation.shp"))
    dem = rasterio.open(os.path.join(project, "attributes", "elevation", "dem", f"domain_{name}_elv.tif"))
    out = {}
    for k, g in enumerate(c["grus"], start=1):
        line = gru_line(c, k)
        pts = [line.interpolate(f, normalized=True) for f in np.linspace(0, 1, 101)]
        ll = gpd.GeoSeries(pts, crs=crs).to_crs(dem.crs)
        z = np.array([v[0] for v in dem.sample([(p.x, p.y) for p in ll])], float)
        mid = gpd.GeoSeries([line.interpolate(0.5, normalized=True)], crs=crs).to_crs(4326).iloc[0]
        lowest = hrus[hrus.GRU_ID == k].sort_values("elev_mean").iloc[0]
        stem = bed_stem_of(c, k) if grow else None
        out[k] = dict(length=float(line.length + (stem.length if stem is not None else 0.0)), slope=float((np.percentile(z, 95) - np.percentile(z, 5)) / line.length),
                      elevation=float(z.mean()), latitude=mid.y, longitude=mid.x, down=int(g.get("to", 0)),
                      land=float(hrus[hrus.GRU_ID == k].HRU_area.sum()), donor=int(lowest.HRU_ID))
    up = {}
    def upstream(k):
        if k not in up:
            up[k] = out[k]["land"] + sum(upstream(j) for j in out if out[j]["down"] == k)
        return up[k]
    for k in out:
        out[k]["width"] = wscale * np.sqrt(upstream(k))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("config", help="domain YAML with grus:")
    p.add_argument("settings", help="directory of the domain's attributes, cold state, trial parameters and forcingFileList.txt")
    p.add_argument("forcing", help="directory of its monthly forcing files")
    p.add_argument("output")
    p.add_argument("--attributes", default="attributes.nc")
    p.add_argument("--cold-state", default="coldState.nc")
    p.add_argument("--trial-params", default="trialParams.nc")
    p.add_argument("--first-month", required=True)
    p.add_argument("--last-month", required=True)
    p.add_argument("--wscale", type=float, default=0.001, help="mizuRoute wscale, m m-1")
    p.add_argument("--grow", action="store_true", help="each reach's length runs on up its bed stem (reach_bed_gru<k>)")
    a = p.parse_args()
    c = load_config(a.config)
    net = reaches(c, a.wscale, a.grow)
    settings, forcing = a.settings, a.forcing
    names = dict(attributes=a.attributes, cold=a.cold_state, trial=a.trial_params)
    with tempfile.TemporaryDirectory() as tmp:
        for k, r in net.items():
            step = os.path.join(tmp, f"gru{k}")
            subprocess.run([sys.executable, os.path.join(HERE, "add_stream_hru.py"), settings, forcing, step,
                            "--attributes", names["attributes"], "--cold-state", names["cold"], "--trial-params", names["trial"],
                            "--first-month", a.first_month, "--last-month", a.last_month, "--gru", str(k),
                            "--donor-hru", str(r["donor"]), "--length", f"{r['length']:.1f}", "--slope", f"{r['slope']:.5f}",
                            "--width", f"{r['width']:.3f}", "--elevation", f"{r['elevation']:.1f}",
                            "--latitude", f"{r['latitude']:.5f}", "--longitude", f"{r['longitude']:.5f}"], check=True)
            settings, forcing = os.path.join(step, "summa_inputs"), os.path.join(step, "forcing")
            names = dict(attributes="attributes.nc", cold="coldState.nc", trial="trialParams.nc")
        os.makedirs(os.path.join(a.output, "summa_inputs"), exist_ok=True)
        for f in ("attributes.nc", "coldState.nc", "trialParams.nc", "forcingFileList.txt"):
            shutil.copy(os.path.join(settings, f), os.path.join(a.output, "summa_inputs", f))
        if os.path.exists(os.path.join(a.output, "forcing")):
            shutil.rmtree(os.path.join(a.output, "forcing"))
        shutil.copytree(forcing, os.path.join(a.output, "forcing"))
    segs = sorted(net)
    with Dataset(os.path.join(a.output, "topology.nc"), "w", format="NETCDF4") as d:
        d.createDimension("hru", len(segs))
        d.createDimension("seg", len(segs))
        for name, dim, val, dtype, units in (("hruId", "hru", segs, "i8", "-"),
                                             ("area", "hru", [net[k]["land"] + net[k]["length"] * net[k]["width"] for k in segs], "f8", "m2"),
                                             ("hruToSegId", "hru", segs, "i8", "-"),
                                             ("segId", "seg", segs, "i8", "-"),
                                             ("downSegId", "seg", [net[k]["down"] for k in segs], "i8", "-"),
                                             ("length", "seg", [net[k]["length"] for k in segs], "f8", "m"),
                                             ("slope", "seg", [net[k]["slope"] for k in segs], "f8", "-")):
            v = d.createVariable(name, dtype, (dim,))
            v.units = units
            v[:] = val
        d.description = "one reach per GRU, written by add_stream_grus.py"
    for k in segs:
        r = net[k]
        print(f"GRU {k} reach -> {r['down']}: {r['length']:.0f} m long, {r['width']:.1f} m wide, slope {r['slope']:.4f}, "
              f"{r['elevation']:.0f} m, donor HRU {r['donor']}")


if __name__ == "__main__":
    main()
