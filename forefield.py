#!/usr/bin/env python3
"""A glacier forefield's braided plain on the reach path, and its wetted area against the gauge's flow, from global data.

The plain is the ground beside the domain's reach path (nhd.gpkg `reach`, ice front to gauge) under SLOPE_MAX on Copernicus
GLO-30 (2011-14) or the domain's bed filled to its sills where that is lower, as the ice has left it since, bare (median NDVI of the clear June-September Sentinel-2 scenes under NDVI_MAX) and not ice in them (median NDSI over
ICE_NDSI and blue over ICE_BLUE, so the outlines' age does not matter); its
stretch is the lowest run of the path through it, gaps under GAP joined, that is a delta or a fan. Water standing in the path in most scenes is a lake:
a plain stretch ending at a lake is its delta (from MIN_DELTA long), one that does not is a fan (from MIN_FAN), else none.
Each scene's wetted area is the water fraction of each plain pixel unmixed from 1.6 um SWIR between dry gravel (the scene's
90th percentile there) and turbid water (SWIR_WATER), as turbid glacial water reads as gravel to NDWI-type tests.
Against the gauge's daily flow it is fitted as SUMMA's wetland spreads, A^2 = A0^2 + s Q: A0 is wetlandMaxArea.

    ./forefield.py DOMAIN_YAML [--first 2017-06-01] [--last 2026-09-30]
      writes <project_dir>/observations/forefield/forefield.json ({kind, length_m, from_gauge_m, elevation_m, plain_km2,
      a0_m2, s_m4_per_m3s, scenes}), forefield.csv (date, wetted_km2, lake_km2, q_cms), forefield_path.csv (the tests every STEP up the path) and forefield.png
"""
import argparse
import csv
import datetime
import glob
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import geopandas as gpd
import matplotlib
import numpy as np
import rasterio
import yaml

os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")  # no S3 listing on each scene's open
os.environ.setdefault("CPL_VSIL_CURL_ALLOWED_EXTENSIONS", ".tif")
from pyproj import Transformer
from rasterio.warp import Resampling, reproject
from rasterio.windows import Window, from_bounds
from scipy import ndimage
from skimage.morphology import reconstruction

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from acquire_lake_area import SCL_BAD, SCL_SNOW, SOURCES, search  # noqa: E402
from acquire_streamflow import fetch_usgs  # noqa: E402
from domain_config import load_config  # noqa: E402

SLOPE_MAX, NDVI_MAX, SWIR_WATER = 4.0, 0.2, 0.03    # degrees, -, reflectance
LAKE_TEST, LAKE_SHARE = (0.3, 0.6, 0.25), 0.5        # NDWI, MNDWI above and blue below (acquire_lake_area.py); share of scenes
ICE_NDSI, ICE_BLUE = 0.4, 0.25                      # median of the scenes
NEAR, STEP, GAP, MIN_FAN, MIN_DELTA = 400.0, 10.0, 100.0, 300.0, 100.0   # m: box around the path, path sampling, gap joined, shortest plains
STORAGE_K = 600.0                                   # s, the fan's wetlandStorageK by default, as the stream searches hold it


def apply(spec):
    """A case spec with `forefield: true` filled from its domain's forefield.json. A fan: the reach is the path above the plain,
    growing up it from the plain's head (grow_from), and the wetland the plain at its low-flow area A0 and median elevation;
    with `flat_area: forefield` its spread above the outlet is the fitted s over 2 wetlandStorageK (`storage_k`, default STORAGE_K).
    A delta: the wetland stays the lake and the delta is a second wetland above it, up to A0 at the plain's elevation."""
    if not spec.get("forefield"):
        return spec
    c = load_config(os.path.join(HERE, "domains", f"{spec['domain']}.yaml"))
    with open(os.path.join(HERE, c["project_dir"], "observations", "forefield", "forefield.json")) as fh:
        f = json.load(fh)
    if f["kind"] == "none":
        return {k: v for k, v in spec.items() if k != "wetland"}
    if f["kind"] == "delta":  # the lake keeps its own keys; the delta above it opens with the ice up to its low-flow area
        return {**spec, "delta": {**spec.get("delta", {}), "area": 0, "max_area": f["a0_m2"], "elevation": f["elevation_m"]}}
    stream = {**spec["stream"], "length": f["path_m"] - f["from_gauge_m"], "grow_from": f["from_gauge_m"]}
    wetland = {**spec.get("wetland", {}), "area": f["a0_m2"], "max_area": f["a0_m2"], "elevation": f["elevation_m"]}
    if wetland.get("flat_area") == "forefield":  # the fitted spread: above its outlet SUMMA drains the fan as a linear reservoir,
        k = float(wetland.get("storage_k", STORAGE_K))  # storing k Q, and spreads it as A^2 = A0^2 + 2 F (V - V0), so A^2 = A0^2 + 2 F k Q = A0^2 + s Q
        wetland = {**wetland, "storage_k": k, "flat_area": round(f["s_m4_per_m3s"] / (2.0 * k), -2)}
    return {**spec, "stream": stream, "wetland": wetland}


def gauge_of(c, domain):
    """The domain's USGS gauge, or that of the domain it was seeded from."""
    g = (c.get("observations") or {}).get("streamflow", {}).get("gauge")
    if g:
        return g
    for f in glob.glob(os.path.join(HERE, "domains", "*.yaml")):
        with open(f) as fh:
            o = yaml.safe_load(fh) or {}
        if c.get("seed_from") and os.path.normpath(o.get("project_dir", "")) == os.path.normpath(c["seed_from"]):
            return o["observations"]["streamflow"]["gauge"]
    raise SystemExit(f"{domain}: no USGS gauge")


def grid_of(item, box):
    """10 m window of a scene over a lon/lat box: transform, shape, CRS and the window."""
    with rasterio.open(item["assets"]["green"]["href"]) as r:
        T = Transformer.from_crs(4326, r.crs, always_xy=True)
        (x0, x1), (y0, y1) = zip(T.transform(box[0], box[1]), T.transform(box[2], box[3]))
        w = from_bounds(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), r.transform).round_offsets().round_lengths()
        return r.window_transform(w), (int(w.height), int(w.width)), r.crs, w


def band(item, key, grid, h):
    """One band on the 10 m grid, as reflectance except the scene classes."""
    a = item["assets"][key]
    _, shape, _, w10 = grid
    with rasterio.open(a["href"]) as r:
        s = 10.0 / r.res[0]
        x = r.read(1, window=Window(w10.col_off * s, w10.row_off * s, w10.width * s, w10.height * s), out_shape=shape,
                   boundless=True, resampling=Resampling.nearest if key == "scl" else Resampling.bilinear)
    if key == "scl":
        return x
    rb = (a.get("raster:bands") or [{}])[0]
    return x * rb.get("scale", 1.0) + (0.0 if h else rb.get("offset", 0.0))


def stretches(on, gap):
    """Bottom and top index of each run of True, gaps of up to `gap` samples joined, from the gauge up."""
    idx = np.flatnonzero(on)
    if not idx.size:
        return []
    runs, start = [], idx[0]
    for a, b in zip(idx[:-1], idx[1:]):
        if b - a > gap + 1:
            runs.append((start, a)); start = b
    runs.append((start, idx[-1]))
    return runs


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("domain")
    p.add_argument("--first", default="2017-06-01")
    p.add_argument("--last", default="2026-09-30")
    p.add_argument("--max-cloud", type=float, default=30, help="scene cloud cover to search below, percent")
    p.add_argument("--threads", type=int, default=12, help="scenes read at once")
    a = p.parse_args()
    c = load_config(a.domain)
    out = os.path.join(HERE, c["project_dir"], "observations", "forefield")
    os.makedirs(out, exist_ok=True)
    utm = f"EPSG:{c['utm_epsg']}"
    path = gpd.read_file(os.path.join(HERE, c["project_dir"], "shapefiles", "nhd.gpkg"), layer="reach").to_crs(utm).geometry.iloc[0]
    box = tuple(gpd.GeoSeries([path.buffer(NEAR)], crs=utm).to_crs(4326).total_bounds)
    items = [i for i in search(SOURCES["sentinel2"], box, a.first, a.last, a.max_cloud) if int(i["properties"]["datetime"][5:7]) in (6, 7, 8, 9)]
    q = fetch_usgs(gauge_of(c, a.domain), a.first, a.last)
    days = {}
    for it in items:  # one tile of each day
        days.setdefault(it["properties"]["datetime"][:10], it)
    grid = None
    for it in days.values():
        try:
            grid = grid_of(it, box)
            break
        except Exception:
            continue

    def read(it):
        """The scene's bands on the grid, or None when it is off the grid, cloudy or snowy."""
        try:
            if grid_of(it, box)[1:3] != grid[1:3]:
                return None
            h = bool(it["properties"].get("earthsearch:boa_offset_applied"))
            scl = band(it, "scl", grid, h)
            bad, snow = np.isin(scl, SCL_BAD).mean(), np.isin(scl, SCL_SNOW).mean()
            if bad > 0.05 or snow > 0.3:
                return None
            print(it["properties"]["datetime"][:10], f"bad {bad:.2f} snow {snow:.2f}", flush=True)
            return it["properties"]["datetime"][:10], {k: band(it, k, grid, h) for k in ("blue", "green", "red", "nir", "swir16")}
        except Exception:
            return None

    with ThreadPoolExecutor(a.threads) as pool:
        scenes = sorted([s for s in pool.map(read, days.values()) if s], key=lambda s: s[0])
    print(f"{len(scenes)} clear scenes of {len(days)} days", flush=True)
    transform, shape, crs, _ = grid
    z = np.full(shape, np.nan, np.float32)
    for f in sorted(glob.glob(os.path.join(HERE, "data/external/Copernicus_GLO30/*.tif"))):
        tmp = np.full(shape, np.nan, np.float32)
        with rasterio.open(f) as r:
            reproject(rasterio.band(r, 1), tmp, dst_transform=transform, dst_crs=crs, resampling=Resampling.bilinear, dst_nodata=np.nan)
        z = np.where(np.isnan(z), tmp, z)
    d = np.arange(0.0, path.length, STEP)  # from the gauge up
    xy = np.array([path.interpolate(path.length - s).coords[0][:2] for s in d])
    xy = np.c_[Transformer.from_crs(utm, crs, always_xy=True).transform(xy[:, 0], xy[:, 1])]
    col, row = (~transform) * (xy[:, 0], xy[:, 1])
    i, j = np.clip(np.floor(col).astype(int), 0, shape[1] - 1), np.clip(np.floor(row).astype(int), 0, shape[0] - 1)
    bed = os.path.join(HERE, c["project_dir"], "attributes", "elevation", "dem", f"domain_{c['domain']}_bedrock_elv_utm.tif")
    if os.path.exists(bed):  # ground the ice has left since the DEM was flown is the bed, its closed basins filled to their sills
        b = np.full(shape, np.nan)
        with rasterio.open(bed) as r:
            reproject(rasterio.band(r, 1), b, dst_transform=transform, dst_crs=crs, resampling=Resampling.bilinear, dst_nodata=np.nan)
        b[(b < -1000) | (b > 9000)] = np.nan
        b[j, i] = np.fmin(b[j, i], np.minimum.accumulate(z[j, i][::-1])[::-1])  # the path carved in at the DEM's, falling to the gauge
        ok = np.isfinite(b)
        b = np.where(ok, b, np.nanmin(b))  # off the bed drains
        seed = b.copy()
        seed[1:-1, 1:-1] = b.max()
        z = np.fmin(z, np.where(ok, reconstruction(seed, b, method="erosion"), np.nan))
    gy, gx = np.gradient(ndimage.uniform_filter(np.nan_to_num(z, nan=np.nanmean(z)), 3), 10.0)
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    with np.errstate(divide="ignore", invalid="ignore"):
        ndvi = np.nanmedian(np.stack([(b["nir"] - b["red"]) / (b["nir"] + b["red"]) for _, b in scenes]), axis=0)
        ndsi = np.nanmedian(np.stack([(b["green"] - b["swir16"]) / (b["green"] + b["swir16"]) for _, b in scenes]), axis=0)
        lakes = np.stack([((b["green"] - b["nir"]) / (b["green"] + b["nir"]) > LAKE_TEST[0])
                          & ((b["green"] - b["swir16"]) / (b["green"] + b["swir16"]) > LAKE_TEST[1]) & (b["blue"] < LAKE_TEST[2]) for _, b in scenes])
    lake = ndimage.binary_opening(lakes.mean(axis=0) >= LAKE_SHARE, iterations=1)
    ice = ndimage.binary_dilation((ndsi > ICE_NDSI) & (np.nanmedian(np.stack([b["blue"] for _, b in scenes]), axis=0) > ICE_BLUE) & ~lake, iterations=2)
    flat = ndimage.binary_opening((slope < SLOPE_MAX) & (ndvi < NDVI_MAX) & ~ice & ~lake, iterations=1)
    near = lambda m: ndimage.binary_dilation(m, iterations=3)[j, i]  # within 30 m of the path
    on_lake = np.flatnonzero(near(lake))
    kind, run = "none", None
    for r in stretches(near(flat) & ~lake[j, i], int(GAP / STEP)):  # the lowest stretch off the lake that is a delta or a fan
        length = (r[1] - r[0] + 1) * STEP
        below = on_lake.size and np.any((on_lake < r[0]) & (on_lake >= r[0] - int(GAP / STEP)))  # a lake within GAP below
        if (below and length >= MIN_DELTA) or (not below and length >= MIN_FAN):
            kind, run = ("delta" if below else "fan"), r
            break
    length = (run[1] - run[0] + 1) * STEP if run else 0.0
    lab, _ = ndimage.label(flat)
    plain = np.isin(lab, np.unique(lab[j[run[0]:run[1] + 1], i[run[0]:run[1] + 1]])[1:]) if run else np.zeros(shape, bool)
    rows = []
    for day, b in scenes:
        dry = np.nanpercentile(b["swir16"][plain], 90) if plain.any() else np.nan
        f = np.clip((dry - b["swir16"]) / (dry - SWIR_WATER), 0, 1) * plain
        rows.append((day, float(np.nansum(f)) * 100.0, float((lakes[len(rows)] & lake).sum()) * 100.0, q.get(datetime.date.fromisoformat(day), np.nan)))
    A, Q = np.array([r[1] for r in rows]), np.array([r[3] for r in rows], float)
    ok = np.isfinite(Q) & (A > 0)
    s, a0sq = np.polyfit(Q[ok], A[ok] ** 2, 1) if ok.sum() > 2 else (np.nan, np.nan)
    res = {"kind": kind, "length_m": round(length), "from_gauge_m": round(run[1] * STEP + STEP) if run else 0,
           "elevation_m": round(float(np.nanmedian(z[j[run[0]:run[1] + 1], i[run[0]:run[1] + 1]])), 1) if run else None,
           "plain_km2": round(plain.sum() * 100.0 / 1e6, 4), "a0_m2": round(float(np.sqrt(max(a0sq, 0.0))), -2) if np.isfinite(a0sq) else None,
           "s_m4_per_m3s": round(float(s), -3) if np.isfinite(s) else None, "scenes": int(ok.sum()), "path_m": round(path.length)}
    with open(os.path.join(out, "forefield.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    with open(os.path.join(out, "forefield_path.csv"), "w", newline="") as fh:  # the tests along the path, from the gauge up
        w = csv.writer(fh)
        w.writerow(["from_gauge_m", "ground_m", "slope_deg", "ndvi", "ice", "lake", "plain"])
        for k in range(len(d)):
            w.writerow([f"{d[k]:.0f}", f"{z[j[k], i[k]]:.1f}", f"{slope[j[k], i[k]]:.1f}", f"{ndvi[j[k], i[k]]:.2f}",
                        int(ice[j[k], i[k]]), int(near(lake)[k]), int(near(flat)[k])])
    with open(os.path.join(out, "forefield.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["date", "wetted_km2", "lake_km2", "q_cms"])
        w.writerows([(r[0], f"{r[1] / 1e6:.4f}", f"{r[2] / 1e6:.4f}", r[3]) for r in rows])
    fig, ax = plt.subplots(1, 2, figsize=(12, 5))
    ax[0].imshow(ndvi, cmap="BrBG", vmin=-0.2, vmax=0.6)
    ax[0].contour(plain, [0.5], colors="r", linewidths=0.8)
    ax[0].contour(ice, [0.5], colors="b", linewidths=0.8)
    ax[0].contour(lake, [0.5], colors="m", linewidths=0.8)
    ax[0].plot(col, row, "k-", lw=0.6)
    ax[0].set_title(f"{kind}: plain (red) {length:.0f} m of path, scene ice (blue), lake (magenta), NDVI", fontsize=9)
    ax[0].set_xticks([]); ax[0].set_yticks([])
    qq = np.linspace(0, np.nanmax(Q[ok]) if ok.any() else 1, 50)
    ax[1].plot(Q[ok], A[ok] / 1e6, "o", ms=4)
    if np.isfinite(s):
        ax[1].plot(qq, np.sqrt(np.maximum(a0sq + s * qq, 0)) / 1e6, "k-", label=f"A0 {res['a0_m2']:.0f} m2, s {s:.3g}")
        ax[1].legend(fontsize=8)
    ax[1].set_xlabel("gauge flow (m3 s-1)"); ax[1].set_ylabel("wetted plain (km2)")
    fig.tight_layout(); fig.savefig(os.path.join(out, "forefield.png"), dpi=110)
    print(json.dumps(res))


if __name__ == "__main__":
    main()
