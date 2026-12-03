#!/usr/bin/env python3
"""SoilGrids 2.0 organic carbon over a domain, as each upland HRU's organic fraction by depth (Lawrence and Slater 2008).

Writes <domain>/attributes/soil_organic/<var>_<depth>.tif (ISRIC WCS, mean prediction) for soc (soil organic carbon, dg kg-1),
ocd (its density, hg m-3) and bdod (bulk density, cg cm-3), and prints for every HRU's upland (domain_type 1) cells, each depth:
  OC      organic carbon by mass, %; a horizon is organic (histic) from 12-18 % up (USDA Soil Taxonomy)
  f_om    organic fraction, organic matter density (carbon density / 0.58) over peat's 130 kg m-3, capped at 1
and the mat depth, the bottom of the deepest horizon with f_om over --mat-frac counted down from the top.

    ./acquire_soil_organic.py data/domain_SlateCreek
"""

import argparse
import glob
import os
import subprocess

import numpy as np
import rasterio
from rasterio.warp import Resampling, reproject

DEPTHS = [("0-5cm", 0.05), ("5-15cm", 0.15), ("15-30cm", 0.30), ("30-60cm", 0.60), ("60-100cm", 1.0)]
SCALE = {"soc": 0.01, "ocd": 0.1, "bdod": 0.01}  # to %, kg m-3, g cm-3
OM_PER_C, PEAT_OM = 1 / 0.58, 130.  # organic matter per carbon; peat's organic matter density, kg m-3
UPLAND = 1


def fetch(var, depth, box, out):
    if not os.path.exists(out):
        url = (f"https://maps.isric.org/mapserv?map=/map/{var}.map&SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage"
               f"&COVERAGEID={var}_{depth}_mean&FORMAT=image/tiff&SUBSET=long({box[0]},{box[2]})&SUBSET=lat({box[1]},{box[3]})"
               "&SUBSETTINGCRS=http://www.opengis.net/def/crs/EPSG/0/4326&OUTPUTCRS=http://www.opengis.net/def/crs/EPSG/0/4326")
        subprocess.run(["curl", "-s", "-m", "300", "--retry", "3", "-o", out, url], check=True)
    with rasterio.open(out) as r:
        a = r.read(1).astype(float)
        a[a <= 0] = np.nan
        return a * SCALE[var], r.transform, r.crs


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("domain", help="a data/domain_<name> folder")
    p.add_argument("--mat-frac", type=float, default=0.5, help="organic fraction that counts as mat")
    a = p.parse_args()
    hru_tif = glob.glob(os.path.join(a.domain, "attributes", "glaciers", "*_hru_id.tif"))[0]
    with rasterio.open(hru_tif) as r:
        hru, tt, tc, b = r.read(1), r.transform, r.crs, r.bounds
    with rasterio.open(hru_tif.replace("_hru_id.tif", "_domain_type.tif")) as r:
        typ = r.read(1)
    out_dir = os.path.join(a.domain, "attributes", "soil_organic")
    os.makedirs(out_dir, exist_ok=True)
    grid = {}
    for var in SCALE:
        for d, _ in DEPTHS:
            v, vt, vc = fetch(var, d, (b.left, b.bottom, b.right, b.top), os.path.join(out_dir, f"{var}_{d}.tif"))
            g = np.full(hru.shape, np.nan)
            reproject(v, g, src_transform=vt, src_crs=vc, dst_transform=tt, dst_crs=tc, src_nodata=np.nan, dst_nodata=np.nan,
                      resampling=Resampling.nearest)
            grid[var, d] = g
    print(f"{os.path.basename(os.path.normpath(a.domain))}: SoilGrids 2.0 per upland HRU, OC % / f_om / bulk density g cm-3")
    print("  HRU  " + "  ".join(f"{d:>17s}" for d, _ in DEPTHS) + "   mat (m)")
    for h in sorted(np.unique(hru[(typ == UPLAND) & (hru > 0)])):
        m = (typ == UPLAND) & (hru == h)
        cols, mat = [], 0.
        for d, bottom in DEPTHS:
            oc, bd = np.nanmean(grid["soc", d][m]), np.nanmean(grid["bdod", d][m])
            f_om = min(1., np.nanmean(grid["ocd", d][m]) * OM_PER_C / PEAT_OM)
            cols.append(f"{oc:5.1f}/{f_om:4.2f}/{bd:4.2f}")
            if f_om > a.mat_frac and mat == (DEPTHS[DEPTHS.index((d, bottom)) - 1][1] if d != DEPTHS[0][0] else 0.):
                mat = bottom
        print(f"  {h:3d}  " + "  ".join(f"{c:>17s}" for c in cols) + f"   {mat:.2f}")


if __name__ == "__main__":
    main()
