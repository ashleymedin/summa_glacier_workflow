#!/usr/bin/env python3
"""The largest late-summer open water along a domain's stream paths, 2003 on, as one mask: proglacial_water.py's lakes.

Every August-September scene of Landsat 5/7/8/9 (30 m, to --s2-from) and Sentinel-2 (10 m, from it) over a box round the
domain's paths (each GRU's on a split domain) is read onto one 10 m UTM grid and tested for water as acquire_lake_area.py does.
A pixel is water in a year when it is water in at least YEAR_SHARE of that year's scenes clear there (no cloud, shadow, fill,
snow or ice; at least MIN_CLEAR of them), so ice cover and a stray scene do not count; the mask is where that holds in at
least MIN_YEARS years, so water on the ice or in a shadow one summer does not count either.

    ./lake_extent.py DOMAIN_YAML OUTPUT.tif [--first 2003] [--last 2026] [--s2-from 2016]
      OUTPUT.tif: band 1 water in at least MIN_YEARS years (1, else 0), band 2 the first year of water, band 3 the number of years
"""
import argparse
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.vrt import WarpedVRT
from rasterio.warp import Resampling
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from acquire_lake_area import QA_BAD, QA_SNOW, SCL_BAD, SCL_SNOW, SOURCES, fetch_token, search  # noqa: E402
from domain_config import load_config  # noqa: E402

PAD, RES, YEAR_SHARE, MIN_CLEAR, MIN_YEARS, MAX_CLOUD = 300.0, 10.0, 0.5, 2, 2, 40   # m round the paths; m grid; share; scenes; years; percent
TEST = (0.3, 0.6, 0.25)   # NDWI, MNDWI above and blue below (acquire_lake_area.py's defaults)


def paths_of(c, crs):
    """The domain's stream paths in crs: one per GRU on a split domain."""
    if c.get("grus"):
        from add_stream_grus import gru_path
        return [gru_path(c, k) for k in range(1, len(c["grus"]) + 1)]
    from nhd_reach import stream_path
    return [stream_path(c["project_dir"], crs)]


def scene(item, src, grid, token):
    """Water and clear on the grid for one scene, or None when it is unreadable or has no clear pixel."""
    crs, transform, shape = grid
    a = item["assets"]
    h = bool(item["properties"].get("earthsearch:boa_offset_applied"))
    out = {}
    try:
        for k, key in (("green", src["green"]), ("nir", src["nir"]), ("blue", "blue"), ("swir16", "swir16"), ("mask", src["mask"])):
            href = a[key]["href"] + ("?" + token if token else "")
            with rasterio.open(href) as r, WarpedVRT(r, crs=crs, transform=transform, width=shape[1], height=shape[0],
                                                       resampling=Resampling.nearest if k == "mask" else Resampling.bilinear) as v:
                x = v.read(1)
            rb = (a[key].get("raster:bands") or [{}])[0]
            out[k] = x if k == "mask" else np.where(x == rb.get("nodata", 0), np.nan, x * rb.get("scale", 1.0) + (0.0 if h else rb.get("offset", 0.0)))
    except Exception as e:
        print("skipped", item["id"], repr(e)[:80], flush=True)
        return None
    m = out["mask"]
    if src["mask"] == "scl":
        bad = np.isin(m, SCL_BAD) | np.isin(m, SCL_SNOW)
    else:
        m = m.astype(np.int64)
        bad = ((m & QA_BAD) > 0) | ((m & QA_SNOW) > 0) | (m == 0)
    G, N, B, S = out["green"], out["nir"], out["blue"], out["swir16"]
    with np.errstate(divide="ignore", invalid="ignore"):
        water = ((G - N) / (G + N) > TEST[0]) & ((G - S) / (G + S) > TEST[1]) & (B < TEST[2])
    clear = ~bad & np.isfinite(G) & np.isfinite(N) & np.isfinite(S) & np.isfinite(B)
    if not clear.any():
        return None
    return int(item["properties"]["datetime"][:4]), water & clear, clear


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("domain"); p.add_argument("output")
    p.add_argument("--first", type=int, default=2003); p.add_argument("--last", type=int, default=2026)
    p.add_argument("--s2-from", type=int, default=2016, help="first year of Sentinel-2 (Landsat before it)")
    p.add_argument("--threads", type=int, default=8)
    a = p.parse_args()
    c = load_config(a.domain)
    crs = f"EPSG:{c['utm_epsg']}"
    area = unary_union([q.buffer(PAD) for q in paths_of(c, crs)])
    x0, y0, x1, y1 = area.bounds
    shape = (int(np.ceil((y1 - y0) / RES)), int(np.ceil((x1 - x0) / RES)))
    grid = (crs, from_origin(x0, y1, RES, RES), shape)
    box = tuple(gpd.GeoSeries([area.envelope], crs=crs).to_crs(4326).total_bounds)
    hits, seen = {}, {}
    for name, y0_, y1_ in (("landsat", a.first, min(a.last, a.s2_from - 1)), ("sentinel2", max(a.first, a.s2_from), a.last)):
        if y1_ < y0_:
            continue
        src = SOURCES[name]
        items = [i for i in search(src, box, f"{y0_}-08-01", f"{y1_}-09-30", MAX_CLOUD) if i["properties"]["datetime"][5:7] in ("08", "09")]
        days = {}
        for it in items:  # one item per day and platform: the tiles of a day overlap
            days.setdefault((it["properties"]["datetime"][:10], it["properties"].get("platform", "")), it)
        print(f"{name}: {len(days)} scene days", flush=True)
        token = fetch_token(src["token"]) if src["token"] else None
        with ThreadPoolExecutor(a.threads) as pool:
            for n, r in enumerate(pool.map(lambda it: scene(it, src, grid, token), days.values())):
                if r is None:
                    continue
                y, w, cl = r
                hits[y] = hits.get(y, 0) + w
                seen[y] = seen.get(y, 0) + cl
    years = sorted(seen)
    water_any = np.zeros(shape, bool)
    first = np.zeros(shape, np.uint16)
    n_years = np.zeros(shape, np.uint16)
    for y in years:
        wet = (seen[y] >= MIN_CLEAR) & (hits[y] >= YEAR_SHARE * np.maximum(seen[y], 1))
        first[wet & ~water_any] = y
        water_any |= wet
        n_years += wet
        print(f"{y}: {int(np.max(seen[y]))} clear scenes at most, water {wet.sum() * RES * RES / 1e6:.4f} km2", flush=True)
    os.makedirs(os.path.dirname(os.path.abspath(a.output)), exist_ok=True)
    with rasterio.open(a.output, "w", driver="GTiff", dtype="uint16", count=3, crs=crs, transform=grid[1], height=shape[0], width=shape[1],
                       nodata=None, compress="deflate") as d:
        d.write((n_years >= MIN_YEARS).astype(np.uint16), 1)
        d.write(np.where(n_years >= MIN_YEARS, first, 0).astype(np.uint16), 2)
        d.write(n_years, 3)
    print(f"water in {MIN_YEARS}+ years {(n_years >= MIN_YEARS).sum() * RES * RES / 1e6:.4f} km2 (any year {water_any.sum() * RES * RES / 1e6:.4f}); wrote {a.output}")


if __name__ == "__main__":
    main()
