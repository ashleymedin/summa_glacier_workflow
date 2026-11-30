#!/usr/bin/env python3
"""Fetch MODIS daily snow cover over a basin and write it as a SUMMA calibration observation file.

The source is MOD10A1F v61 (Terra, 500 m, cloud-gap-filled NDSI snow cover) from NSIDC, behind a NASA
Earthdata login in ~/.netrc. Each pixel's NDSI snow cover becomes a snow-covered fraction by Salomonson
and Appel (2004), fSCA = 1.45 NDSI - 0.01, clipped to [0, 1]; the basin value is the mean over the
polygons' pixels. A pixel counts only when its last clear view is at most --persistence days old, so
polar night and long cloud carry no weight; a day counts only when --min-valid of the basin is seen.

It compares with SUMMA's scalarGroundSnowFraction as an area-weighted domain mean. Granules are read
one at a time and deleted; each day's basin value is kept in a CSV beside the output, so a stopped
download resumes where it left off.

    ./acquire_modis_snow.py --shapes data/domain_SlateCreek/shapefiles/catchment/SlateCreek_GRUs.shp \\
        --start 2004-10-01 --end 2026-09-30 --utc-offset -9 \\
        data/domain_SlateCreek/observations/calibration/slatecreek_modis_sca.nc

The file holds `sca_obs` (fraction), each value the local solar day of the Terra overpass, stamped at
its end on the UTC clock the forcing is on.
"""

import argparse
import concurrent.futures as cf
import datetime as dt
import json
import math
import os
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.features import geometry_mask

from observation_netcdf import write_observations

SHORT_NAME, VERSION = "MOD10A1F", "61"
GRID = "MOD_Grid_Snow_500m"
SINUSOIDAL = "+proj=sinu +lon_0=0 +x_0=0 +y_0=0 +R=6371007.181 +units=m +no_defs"
TILE = 1111950.5197665  # sinusoidal tile width, m
GDAL_TRANSLATE = os.environ.get("GDAL_TRANSLATE_HDF4", os.path.expanduser("~/miniconda3/envs/ngen/bin/gdal_translate"))


def tiles(bounds):
    """MODIS sinusoidal tiles (h, v) the bounds (in sinusoidal metres) touch."""
    x0, y0, x1, y1 = bounds
    hs = range(int(math.floor(x0 / TILE)) + 18, int(math.floor(x1 / TILE)) + 19)
    vs = range(8 - int(math.floor(y1 / TILE)), 8 - int(math.floor(y0 / TILE)) + 1)
    return {f"h{h:02d}v{v:02d}" for h in hs for v in vs}


def granules(bbox, start, end, want):
    """(date, tile, url) of every MOD10A1F granule over the box, from CMR, keeping only the wanted tiles."""
    out, page = [], 1
    while True:
        q = urllib.parse.urlencode({"short_name": SHORT_NAME, "version": VERSION, "page_size": 2000, "page_num": page,
                                    "bounding_box": ",".join(f"{v:.4f}" for v in bbox),
                                    "temporal": f"{start}T00:00:00Z,{end}T23:59:59Z"})
        with urllib.request.urlopen(f"https://cmr.earthdata.nasa.gov/search/granules.json?{q}") as r:
            entries = json.load(r)["feed"]["entry"]
        for e in entries:
            name = e["producer_granule_id"]
            tile = name.split(".")[2]
            if tile in want:
                url = next(x["href"] for x in e["links"] if x["href"].startswith("https") and x["href"].endswith(".hdf"))
                out.append((dt.datetime.strptime(name.split(".")[1][1:], "%Y%j").date(), tile, url))
        if len(entries) < 2000:
            return out
        page += 1


def read_layer(hdf, layer, window):
    """One HDF4-EOS layer cut to the window (sinusoidal xmin ymax xmax ymin), with its transform."""
    with tempfile.NamedTemporaryFile(suffix=".tif") as tif:
        subprocess.run([GDAL_TRANSLATE, "-q", "-projwin", *map(str, window), f'HDF4_EOS:EOS_GRID:"{hdf}":{GRID}:{layer}',
                        tif.name], check=True)
        with rasterio.open(tif.name) as s:
            return s.read(1), s.transform


def basin_fraction(url, shapes, window, persistence):
    """Snow-covered fraction and seen fraction of the basin pixels in one granule."""
    with tempfile.TemporaryDirectory() as tmp:
        hdf = os.path.join(tmp, os.path.basename(url))
        with tempfile.NamedTemporaryFile() as jar:
            subprocess.run(["curl", "-sS", "-f", "-n", "-L", "--retry", "5", "-c", jar.name, "-b", jar.name, "-o", hdf, url],
                           check=True)
        ndsi, transform = read_layer(hdf, "CGF_NDSI_Snow_Cover", window)
        age, _ = read_layer(hdf, "Cloud_Persistence", window)
    inside = ~geometry_mask(shapes, ndsi.shape, transform)
    ok = inside & (ndsi <= 100) & (age <= persistence)
    fsca = np.clip(1.45 * ndsi[ok] / 100.0 - 0.01, 0.0, 1.0)
    return (float(fsca.mean()) if ok.any() else np.nan), float(ok.sum() / max(inside.sum(), 1)), int(inside.sum())


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--shapes", required=True, help="polygons of the basin (GRUs or HRUs), dissolved into one")
    p.add_argument("--start", required=True)
    p.add_argument("--end", required=True)
    p.add_argument("--utc-offset", type=float, required=True, help="basin's standard time, hours from UTC (solar day)")
    p.add_argument("--persistence", type=int, default=5, help="oldest clear view a pixel may carry, days")
    p.add_argument("--min-valid", type=float, default=0.7, help="fraction of the basin that has to be seen")
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("output")
    a = p.parse_args()

    basin = gpd.read_file(a.shapes).dissolve()
    sinu = basin.to_crs(SINUSOIDAL)
    x0, y0, x1, y1 = sinu.total_bounds
    window = (x0 - 1000, y1 + 1000, x1 + 1000, y0 - 1000)
    want = tiles(sinu.total_bounds)
    if len(want) != 1:
        sys.exit(f"the basin spans tiles {sorted(want)}; one tile per basin only")
    shapes = list(sinu.geometry)
    found = granules(basin.to_crs("EPSG:4326").total_bounds, a.start, a.end, want)
    print(f"{len(found)} granules of {SHORT_NAME} tile {want.pop()}", flush=True)

    cache = a.output.replace(".nc", "_days.csv")
    done = {}
    if os.path.exists(cache):
        for line in open(cache).read().split("\n")[1:]:
            if line:
                d, f, s, n = line.split(",")
                done[dt.date.fromisoformat(d)] = (float(f), float(s), int(n))
    todo = [(d, u) for d, _, u in found if d not in done]
    with open(cache, "a") as out:
        if not done:
            out.write("date,fsca,seen,pixels\n")
        with cf.ThreadPoolExecutor(a.workers) as pool:
            jobs = {pool.submit(basin_fraction, u, shapes, window, a.persistence): d for d, u in todo}
            for i, j in enumerate(cf.as_completed(jobs), 1):
                d = jobs[j]
                try:
                    done[d] = j.result()
                except subprocess.CalledProcessError as e:
                    print(f"{d}: {e}", flush=True)
                    continue
                out.write(f"{d},{done[d][0]},{done[d][1]},{done[d][2]}\n")
                out.flush()
                if i % 200 == 0:
                    print(f"{i}/{len(todo)}", flush=True)

    days = sorted(done)
    shift = dt.timedelta(hours=-a.utc_offset)  # local midnight on the UTC clock
    starts = [dt.datetime.combine(d, dt.time()) + shift for d in days]
    ends = [s + dt.timedelta(days=1) for s in starts]
    values = [done[d][0] if done[d][1] >= a.min_valid else np.nan for d in days]
    write_observations(
        a.output, starts, ends, values, varname="sca_obs", units="-", long_name="MODIS snow-covered fraction of the basin",
        attrs={"title": "MODIS snow-covered fraction, for SUMMA calibration",
               "source": f"NSIDC {SHORT_NAME} v{VERSION} CGF_NDSI_Snow_Cover, fSCA = 1.45 NDSI - 0.01 (Salomonson and Appel 2004)",
               "comment": f"Mean over {os.path.basename(a.shapes)}; pixels with a clear view at most {a.persistence} days old; "
                          f"days with under {a.min_valid:.0%} of the basin seen are missing. Local solar days (UTC{a.utc_offset:+g}).",
               "history": f"created {dt.date.today()} by acquire_modis_snow.py"},
        time_zone="UTC+0")
    print(f"{a.output}: {np.isfinite(values).sum()} of {len(days)} days")


if __name__ == "__main__":
    main()
