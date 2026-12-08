#!/usr/bin/env python3
"""Where a stream case's proglacial water is a lake, a delta or a fan, by one rule for every basin and setup.

Along each reach path (the gauge up the bed to the glacier head; one per GRU on a split domain):

  1. Water seen is a lake. A patch of late-summer open water (the domain's `proglacial.water` masks, lake_extent.py: water in
     at least two late summers since 2003) touching the path, at least MIN_LAKE m2, compact (its minimum rotated rectangle under
     MAX_ELONG times as long as wide, so a braided channel is not a lake) and mostly off today's ice, is a lake: its footprint
     is its basin, its mean depth 0.104 A^0.42 (Huggel et al. 2002).
  2. Where the ice has gone, the water decides. A closed basin of the case's glacier-grid bed on the path (bed_lake.py's
     carving) that the late-summer imagery shows free of ice (plot_glacier_end.observed: the last survey and the late scenes) is a
     lake only if water lies on it (rule 1); dry, it is a bed artifact (Millan's thickness too deep there, or a filled hollow).
     Under ice today it cannot be checked: a candidate for projections, not a lake in the hindcast. The late ground DEM
     (`proglacial.late_dem`) says how far the bed lies below today's ground there.
  3. Flat ground with a wide floor is a plain: a delta if it ends at a lake, a fan otherwise (forefield.py's forefield.json).
  4. The rest of the path is reach.

Writes <project_dir>/observations/proglacial/proglacial.json (lakes, plain, candidates, artifacts per path; each lake with its
footprint, surface elevation on Copernicus and share under the case's start ice, which build_cases.py's `proglacial` key takes)
and prints a table;
--check compares it with the case's cases.yaml wetlands and says where they differ.

    ./proglacial_water.py CASE [--check]
"""
import argparse
import glob
import json
import os
import sys

import geopandas as gpd
import netCDF4 as nc4
import numpy as np
import yaml
from pyproj import Transformer
from scipy.ndimage import label
from shapely.geometry import Point
from shapely.ops import linemerge
from skimage.morphology import reconstruction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from bed_lake import sample  # noqa: E402
from compare_glacier_change import THICK4AREA  # noqa: E402
from domain_config import load_config  # noqa: E402
from glacier_cold_state import grid_transforms  # noqa: E402

MIN_LAKE, MAX_ELONG, NEAR = 5000.0, 3.0, 30.0   # m2 smallest lake; long over short side of a compact patch; m from the path
MIN_DEPTH, TOL, STEP, MIN_BASIN = 0.5, 3.0, 5.0, 2000.0   # m deepest water of a basin; m late DEM to bed; m path sampling; m2 smallest basin
COP = os.path.join(HERE, "data", "external", "Copernicus_GLO30", "*.tif")


def huggel_depth(area):
    """Mean depth (m) of a glacial lake of area (m2), Huggel et al. (2002)."""
    return 0.104 * area ** 0.42


def water_lakes(tifs, crs, path=None):
    """The water patches of the masks of at least MIN_LAKE (touching the path, if given): [(polygon, area m2, elongation)]."""
    from plot_lake_end import water_shape
    from shapely.ops import unary_union
    shapes = [water_shape(t, crs) for t in tifs]
    water = unary_union([s for s in shapes if s is not None]) if any(s is not None for s in shapes) else None
    out = []
    for g in getattr(water, "geoms", [water]) if water is not None else []:
        if g.area < MIN_LAKE or (path is not None and g.distance(path) > NEAR):
            continue
        xs, ys = g.minimum_rotated_rectangle.exterior.coords.xy
        sides = sorted(np.hypot(np.diff(xs[:3]), np.diff(ys[:3])))
        out.append((g, g.area, sides[1] / max(sides[0], 1.0)))
    return out


def cells_in(g, step=10.0):
    """Points every `step` m inside a polygon, as x and y arrays."""
    x0, y0, x1, y1 = g.bounds
    xs, ys = np.meshgrid(np.arange(x0 + step / 2, x1, step), np.arange(y0 + step / 2, y1, step))
    inside = np.array([g.contains(Point(x, y)) for x, y in zip(xs.ravel(), ys.ravel())], bool)
    return xs.ravel()[inside], ys.ravel()[inside]


def under_start_ice(at, cs, tr, g):
    """The share of a lake footprint under the case's start ice (thicker than THICK4AREA on a glacier grid), 0 off the grids."""
    xs, ys = cells_in(g)
    ice = np.zeros(xs.size, bool)
    s0 = np.ma.filled(cs["surface_elev"][:].astype(float), np.nan)
    for u in range(at.dimensions["gru"].size):
        for k in range(at.dimensions["grid"].size):
            gid, ny, nx = int(at["gridId"][k, u]), int(at["ny"][k, u]), int(at["nx"][k, u])
            if gid <= 0:
                continue
            bed = np.ma.filled(at["bed_elev"][:ny, :nx, k, u].astype(float), np.nan)
            col, row = (~tr[gid]) * (xs, ys)
            i, j = np.floor(col).astype(int), np.floor(row).astype(int)
            on = (i >= 0) & (i < nx) & (j >= 0) & (j < ny)
            thick = s0[:ny, :nx, k, u] - bed
            ice[on] |= np.nan_to_num(thick[j[on], i[on]]) > THICK4AREA
    return round(float(ice.mean()), 2) if xs.size else 0.0


def bed_basins(at, cs, tr, crs, path, late, ice_today):
    """The closed basins of the bed on the path, each with what the late DEM says of it."""
    xy = np.array([path.interpolate(s).coords[0] for s in np.arange(0.0, path.length, STEP)])
    to_ll = Transformer.from_crs(crs, 4326, always_xy=True)
    lon, lat = to_ll.transform(xy[:, 0], xy[:, 1])
    cop = sorted(glob.glob(COP))
    zpath = sample(cop, np.asarray(lon), np.asarray(lat))
    s0 = np.ma.filled(cs["surface_elev"][:].astype(float), np.nan)
    out = []
    for u in range(at.dimensions["gru"].size):
        for g in range(at.dimensions["grid"].size):
            gid, ny, nx = int(at["gridId"][g, u]), int(at["ny"][g, u]), int(at["nx"][g, u])
            if gid <= 0:
                continue
            t = tr[gid]
            cell = abs(t.a * t.e)
            bed = np.ma.filled(at["bed_elev"][:ny, :nx, g, u].astype(float), np.nan)
            col, row = (~t) * (xy[:, 0], xy[:, 1])
            i, j = np.floor(col).astype(int), np.floor(row).astype(int)
            on = (i >= 0) & (i < nx) & (j >= 0) & (j < ny) & np.isfinite(zpath)
            if not on.any():
                continue
            valid = np.isfinite(bed)
            carved = np.where(valid, bed, -1e4)  # off the grid drains
            np.minimum.at(carved, (j[on], i[on]), zpath[on])
            seed = carved.copy()
            seed[1:-1, 1:-1] = carved.max()
            seed[~valid] = carved[~valid]
            filled = reconstruction(seed, carved, method="erosion")
            depth = np.where(valid, filled - carved, 0.0)
            basins, _ = label(depth >= MIN_DEPTH)
            jj, ii = np.mgrid[0:ny, 0:nx]
            cx, cy = t * (ii + 0.5, jj + 0.5)
            for k in np.unique(basins[j[on], i[on]]):
                m = basins == k
                if k == 0 or m.sum() * cell < MIN_BASIN:
                    continue
                blon, blat = to_ll.transform(cx[m], cy[m])
                zl = sample(late, np.asarray(blon), np.asarray(blat))
                free = ~ice_today(cx[m], cy[m])
                seen = free & np.isfinite(zl)
                under = float(((s0[:ny, :nx, g, u] - bed) > THICK4AREA)[m].mean())
                out.append(dict(area_m2=round(float(m.sum() * cell)), sill=round(float(filled[m].max()), 1),
                                max_depth=round(float(depth[m].max()), 1), mean_depth=round(float(depth[m].mean()), 1),
                                under_start_ice=round(under, 2), ice_free_today=round(float(free.mean()), 2),
                                late_minus_bed=round(float(np.mean(zl[seen] - bed[m][seen])), 1) if seen.any() else None,
                                lon=round(float(np.mean(blon)), 4), lat=round(float(np.mean(blat)), 4),
                                cells=[(float(x), float(y)) for x, y in zip(cx[m], cy[m])]))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("case")
    ap.add_argument("--check", action="store_true", help="compare with the case's cases.yaml wetlands")
    a = ap.parse_args()
    spec = yaml.safe_load(open(os.path.join(HERE, "cases.yaml")))[a.case]
    c = load_config(os.path.join(HERE, "domains", f"{spec['domain']}.yaml"))
    obs_name = spec["domain"].replace("_general", "")  # observations are the added-data domain's
    o = load_config(os.path.join(HERE, "domains", f"{obs_name}.yaml"))
    pg = o.get("proglacial") or {}
    if not pg.get("water") or not pg.get("late_dem"):
        raise SystemExit(f"{obs_name}.yaml: no proglacial water masks or late DEM")
    tr, crs = grid_transforms(c["project_dir"], c["domain"], c["utm_epsg"])
    c["utm_crs"] = crs
    if c.get("grus"):
        from add_stream_grus import gru_path
        paths = [(f"R{k}", gru_path(c, k)) for k in range(1, len(c["grus"]) + 1)]
    else:
        from nhd_reach import stream_path
        paths = [("R", stream_path(c["project_dir"], crs))]
    import rasterio
    import plot_glacier_end as pge
    from rasterio.features import geometry_mask
    obs_dir = o["project_dir"]
    with rasterio.open(os.path.join(HERE, obs_dir, "attributes", "elevation", "dem", f"domain_{o['domain']}_glacier_elv_utm.tif")) as like:
        start_debris = pge.on_grid(os.path.join(HERE, obs_dir, "attributes", "glaciers", f"domain_{o['domain']}_domain_type.tif"), like) == 4
        basin = gpd.read_file(glob.glob(os.path.join(HERE, obs_dir, "shapefiles", "river_basins", "*.shp"))[0]).to_crs(like.crs)
        in_basin = geometry_mask(list(basin.geometry), transform=like.transform, invert=True, out_shape=like.shape)
        _, last_date, scene_dates, glacier_now, _ = pge.observed(c, o, like, start_debris, in_basin)
        gt, gcrs = like.transform, like.crs
    to_g = Transformer.from_crs(crs, gcrs, always_xy=True)

    def ice_today(x, y):
        """Whether each point is ice in the late imagery (the last survey less the scenes' bare cells)."""
        gx, gy = to_g.transform(np.asarray(x), np.asarray(y))
        col, row = (~gt) * (np.asarray(gx), np.asarray(gy))
        r, k = np.floor(row).astype(int), np.floor(col).astype(int)
        ok = (r >= 0) & (r < glacier_now.shape[0]) & (k >= 0) & (k < glacier_now.shape[1])
        return np.where(ok, glacier_now[np.clip(r, 0, glacier_now.shape[0] - 1), np.clip(k, 0, glacier_now.shape[1] - 1)], False)
    def on_ice(g):
        """The share of a water patch on today's ice."""
        xs, ys = cells_in(g)
        return float(ice_today(xs, ys).mean()) if xs.size else 0.0
    to_ll = Transformer.from_crs(crs, 4326, always_xy=True)

    def surface_of(g):
        """A lake's surface elevation (m): the median of Copernicus GLO-30 over its footprint."""
        lon, lat = to_ll.transform(*cells_in(g))
        z = sample(sorted(glob.glob(COP)), np.asarray(lon), np.asarray(lat))
        return round(float(np.nanmedian(z)), 1)
    late = sorted(glob.glob(os.path.join(HERE, pg["late_dem"], "*.tif")))
    tifs = [os.path.join(HERE, t) for t in pg["water"]]
    ff = os.path.join(HERE, c["project_dir"], "observations", "forefield", "forefield.json")
    plain = json.load(open(ff)) if os.path.exists(ff) and not c.get("grus") else None
    inputs = os.path.join(HERE, spec["dest"], "summa_inputs")
    result = {"case": a.case, "crs": str(crs), "last_survey": last_date, "scenes": scene_dates, "paths": {}}
    with nc4.Dataset(os.path.join(inputs, "attributes.nc")) as at, nc4.Dataset(os.path.join(inputs, "coldState.nc")) as cs:
        for name, path in paths:
            path = linemerge(path) if path.geom_type == "MultiLineString" else path
            lakes = []
            for g, area, elong in water_lakes(tifs, crs, path):
                if elong >= MAX_ELONG or on_ice(g) > 0.5:  # a braided thread, or water on today's ice (shadow, slush)
                    continue
                c0 = gpd.GeoSeries([g.centroid], crs=crs).to_crs(4326).iloc[0]
                lakes.append(dict(source="water", area_m2=round(area), elongation=round(elong, 1), depth=round(huggel_depth(area), 1),
                                  elevation=surface_of(g), under_start_ice=under_start_ice(at, cs, tr, g),
                                  lon=round(c0.x, 4), lat=round(c0.y, 4), from_gauge_m=round(path.length - path.project(g.centroid)),
                                  footprint=g.wkt))
            basins = bed_basins(at, cs, tr, crs, path, late, ice_today)
            polys = [g for g, _, e in water_lakes(tifs, crs) if e < MAX_ELONG and on_ice(g) <= 0.5]  # any lake of the domain, whichever path finds it
            seen_keys, candidates, artifacts = set(), [], []
            for b in basins:
                key = (b["lon"], b["lat"], b["area_m2"])  # the same basin on two grids
                if key in seen_keys:
                    continue
                seen_keys.add(key)
                pts = [Point(*q) for q in b.pop("cells")]
                wet = any(any(g.buffer(25.0).contains(q) for q in pts) for g in polys)
                if wet:
                    continue  # the lake rule 1 already has
                (artifacts if b["ice_free_today"] >= 0.5 else candidates).append(b)
            kind = None
            if plain and plain.get("kind") in ("delta", "fan"):
                kind = "delta" if lakes else "fan"
            result["paths"][name] = {"lakes": lakes, "plain": None if kind is None else {**{k: plain[k] for k in ("length_m", "from_gauge_m", "plain_km2", "a0_m2", "s_m4_per_m3s") if k in plain}, "kind": kind},
                                     "candidates": candidates, "artifacts": artifacts}
    out = os.path.join(HERE, c["project_dir"], "observations", "proglacial")
    os.makedirs(out, exist_ok=True)
    json.dump(result, open(os.path.join(out, "proglacial.json"), "w"), indent=1)
    for name, p in result["paths"].items():
        print(f"{a.case} {name}: lakes " + (", ".join(f"{lk['source']} {lk['area_m2'] / 1e6:.3f} km2 at {lk['from_gauge_m']} m" for lk in p["lakes"]) or "none")
              + f"; plain {p['plain']['kind'] if p['plain'] else 'none'}; candidates "
              + (", ".join(f"{b['area_m2'] / 1e6:.3f} km2 {b['max_depth']} m deep" for b in p["candidates"]) or "none") + "; artifacts "
              + (", ".join(f"{b['area_m2'] / 1e6:.3f} km2 {b['max_depth']} m deep at {b['lon']}, {b['lat']}" for b in p["artifacts"]) or "none"))
    print("wrote", os.path.join(out, "proglacial.json"))
    if a.check:
        wets = spec.get("wetland")
        wets = wets if isinstance(wets, list) else [wets] if wets else []
        n_rule = sum(len(p["lakes"]) for p in result["paths"].values())
        n_case = sum(1 for w in wets if w.get("basin") == "bed" or w.get("use_mask") == 0 or "mask" in w or (w.get("area", 1) == 0 and not spec.get("forefield")))
        bed_case = [w for w in wets if w.get("basin") == "bed" and w.get("under_ice")]
        print(f"check: the rule gives {n_rule} lake(s), cases.yaml {n_case};"
              + (f" cases.yaml opens {len(bed_case)} lake(s) from under-ice bed basins, which the rule leaves out (under ice today: candidates; free and dry: artifacts)" if bed_case else ""))


if __name__ == "__main__":
    main()
