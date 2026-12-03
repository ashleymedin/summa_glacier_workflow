#!/usr/bin/env python3
"""Each reach's share of sky hidden by its valley walls and bank vegetation (SUMMA streamShadeFrac), from the surface DEM,
ESA WorldCover 2021 and Meta's 1 m canopy height (Tolan et al. 2024).

At points every --step m along each GRU's reach (add_stream_grus.py), on each bank, the horizon angle is the steepest of the
terrain out to --reach-out m across the valley and the bank canopy, the strip from the channel edge out --strip m: its height
(the 90th percentile of the canopy-height cells there) seen from the channel centre, counted for the share of the strip
WorldCover calls tree or shrub. A long channel of horizon angles b1 and b2 sees 1 - (sin b1 + sin b2)/2 of the sky
(cosine-weighted), so the reach's shade is the mean of (sin b1 + sin b2)/2. Diffuse view only: the sun's path is not followed.
A one-GRU domain's reach is nhd.gpkg `reach` (ice front to gauge), on a fan only the path above the plain (forefield.json), at
--width; it is GRU 1 in the output.

    ./stream_shade.py domains/slate_creek.yaml
    ./stream_shade.py domains/gulkana.yaml --width 3.5
"""
import argparse
import json
import os
import urllib.request

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.windows import from_bounds
from shapely.geometry import LineString, box

import add_stream_grus as A
from domain_config import load_config

CHM_TILES = "https://dataforgood-fb-data.s3.amazonaws.com/forests/v1/alsgedi_global_v6_float/tiles.geojson"
CHM = "/vsicurl/https://dataforgood-fb-data.s3.amazonaws.com/forests/v1/alsgedi_global_v6_float/chm/{}.tif"
PC_STAC, PC_TOKEN = "https://planetarycomputer.microsoft.com/api/stac/v1/search", \
    "https://planetarycomputer.microsoft.com/api/sas/v1/token/{collection}"
WOODY = (10, 20)  # WorldCover tree cover, shrubland


def worldcover_items(bbox):
    q = json.dumps({"collections": ["esa-worldcover"], "bbox": list(bbox), "limit": 50,
                    "query": {"esa_worldcover:product_version": {"eq": "2.0.0"}}}).encode()
    with urllib.request.urlopen(urllib.request.Request(PC_STAC, q, {"Content-Type": "application/json"})) as r:
        items = json.load(r)["features"]
    with urllib.request.urlopen(PC_TOKEN.format(collection="esa-worldcover")) as r:
        token = json.load(r)["token"]
    return [i["assets"]["map"]["href"] + "?" + token for i in items]


def sample_window(paths, geom_ll, fill):
    """The cells of the first raster covering a lon/lat polygon, as a flat array of the cells inside it."""
    from rasterio.features import geometry_mask
    for p in paths:
        with rasterio.open(p) as s:
            g = gpd.GeoSeries([geom_ll], crs=4326).to_crs(s.crs).iloc[0]
            if not box(*s.bounds).contains(g.centroid):
                continue
            w = from_bounds(*g.bounds, transform=s.transform).round_offsets().round_lengths()
            a = s.read(1, window=w, boundless=True, fill_value=fill)
            inside = ~geometry_mask([g], out_shape=a.shape, transform=s.window_transform(w))
            return a[inside]
    return np.array([])


def one_reach(c, width):
    """{1: (line, width, name)}: a one-GRU domain's reach in its UTM, nhd.gpkg `reach` from the ice front, on a fan the path above the plain."""
    if width is None:
        raise SystemExit("a one-GRU domain needs --width, its case's stream width")
    line = gpd.read_file(os.path.join(c["project_dir"], "shapefiles", "nhd.gpkg"), layer="reach").to_crs(c["utm_crs"]).geometry.iloc[0]
    ff = os.path.join(c["project_dir"], "observations", "forefield", "forefield.json")
    f = json.load(open(ff)) if os.path.exists(ff) else {"kind": "none"}
    if f["kind"] == "fan":  # the model's reach stops at the plain's head; the plain is a wetland
        from shapely.ops import substring
        line = substring(line, 0, line.length - f["from_gauge_m"])
    return {1: (line, width, f"reach, {f['kind']}")}


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("domain", help="a domain YAML, multi-GRU (grus:) or one GRU with a reach in nhd.gpkg")
    p.add_argument("--step", type=float, default=250., help="spacing of the points along each reach (m)")
    p.add_argument("--strip", type=float, default=20., help="bank strip beyond the channel edge (m)")
    p.add_argument("--reach-out", type=float, default=3000., help="how far across the valley the terrain horizon looks (m)")
    p.add_argument("--wscale", type=float, default=0.001, help="mizuRoute wscale, m m-1, as add_stream_grus.py")
    p.add_argument("--width", type=float, help="a one-GRU domain's reach width, the case's stream width (m)")
    a = p.parse_args()
    c = load_config(a.domain)
    crs = c["utm_crs"]
    reach = one_reach(c, a.width) if "grus" not in c else \
        {k: (A.gru_line(c, k), v["width"], c["grus"][k - 1]["name"]) for k, v in A.reaches(c, a.wscale).items()}
    dem = rasterio.open(os.path.join(c["project_dir"], "attributes", "elevation", "dem", f"domain_{c['domain']}_elv.tif"))
    tiles = gpd.read_file(CHM_TILES)
    lat_max, lon_min, lat_min, lon_max = (float(v) for v in c["bounding_box"].split("/"))
    chm = [CHM.format(t) for t in tiles[tiles.intersects(box(lon_min, lat_min, lon_max, lat_max))].tile]
    wc = worldcover_items((lon_min, lat_min, lon_max, lat_max))
    to_ll = lambda geom: gpd.GeoSeries([geom], crs=crs).to_crs(4326).iloc[0]
    out = {}
    for k, (line, width, name) in reach.items():
        rows = []
        for s in np.arange(a.step / 2, line.length, a.step):
            pt, ahead = line.interpolate(s), line.interpolate(min(s + 10, line.length))
            behind = line.interpolate(max(s - 10, 0))
            dx, dy = ahead.x - behind.x, ahead.y - behind.y
            nx, ny = -dy / np.hypot(dx, dy), dx / np.hypot(dx, dy)  # the left bank's normal
            z0 = next(dem.sample([(to_ll(pt).x, to_ll(pt).y)]))[0]
            sides = []
            for sgn in (1, -1):
                d = np.arange(width / 2 + 30, a.reach_out, 30.)
                pts = gpd.GeoSeries(gpd.points_from_xy(pt.x + sgn * nx * d, pt.y + sgn * ny * d), crs=crs).to_crs(4326)
                z = np.array([v[0] for v in dem.sample(zip(pts.x, pts.y))], float)
                b_terr = max(0., float(np.max(np.arctan2(z - z0, d))))
                e0, e1 = width / 2, width / 2 + a.strip
                poly = gpd.GeoSeries([LineString([(pt.x + sgn * nx * e0, pt.y + sgn * ny * e0),
                                                  (pt.x + sgn * nx * e1, pt.y + sgn * ny * e1)])], crs=crs).buffer(a.step / 2, cap_style=2).iloc[0]
                poly_ll = to_ll(poly)
                cls = sample_window(wc, poly_ll, 0)
                woody = float(np.mean(np.isin(cls, WOODY))) if cls.size else 0.
                h = sample_window(chm, poly_ll, 0)
                h90 = float(np.percentile(h, 90)) if h.size else 0.
                b_veg = np.arctan2(h90, width / 2)
                hidden = max(np.sin(b_terr), woody * np.sin(b_veg) + (1 - woody) * np.sin(b_terr))
                sides.append((hidden, np.degrees(b_terr), woody, h90))
            rows.append(sides)
        r = np.array(rows)  # (point, side, [hidden, terrain deg, woody, h90])
        out[k] = dict(shade=float(r[:, :, 0].mean()), terrain_only=float(np.sin(np.radians(r[:, :, 1])).mean()),
                      woody=float(r[:, :, 2].mean()), canopy_h90=float(r[:, :, 3].mean()), width=width, points=len(rows))
        print(f"GRU {k} ({name}): width {width:.1f} m, {len(rows)} points; terrain alone {out[k]['terrain_only']:.3f}, "
              f"bank woody share {out[k]['woody']:.2f}, canopy p90 {out[k]['canopy_h90']:.1f} m -> streamShadeFrac {out[k]['shade']:.3f}")
    path = os.path.join(c["project_dir"], "attributes", "stream_shade.json")
    json.dump(out, open(path, "w"), indent=1)
    print(f"-> {path}")


if __name__ == "__main__":
    main()
