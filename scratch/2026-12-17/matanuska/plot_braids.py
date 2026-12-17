#!/usr/bin/env python3
"""Matanuska River on Sentinel-2 (1 August 2026): (a) the tongue of Matanuska Glacier with the open water of check_glacier_imagery.py
(2025-09-28 and 2026-08-01 scenes), then three stretches of the main stem down to Palmer, each with the NHD Matanuska River.

    python scratch/2026-12-17/matanuska/plot_braids.py OUT.png
"""
import os
import sys

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio
from rasterio.warp import Resampling, reproject
from shapely.geometry import Point, box
from shapely.ops import linemerge, unary_union

HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, HERE)
from plot_proglacial import sentinel2  # noqa: E402

SCENE = "S2B_MSIL2A_20260801T212519_R043_T06VVP_20260801T232136"
CODE = 32606
D = os.path.join(HERE, "data/domain_Matanuska")


def water_on(path, x0, y0, x1, y1, res=10.0):
    """The scene's water class (4) on the panel's 10 m grid."""
    n = int((x1 - x0) / res)
    out = np.zeros((n, n), np.uint8)
    with rasterio.open(path) as s:
        reproject(s.read(1), out, src_transform=s.transform, src_crs=s.crs, dst_transform=rasterio.transform.from_origin(x0, y1, res, res),
                  dst_crs=f"EPSG:{CODE}", resampling=Resampling.nearest)
    return out == 4


def scene_over(cx, cy, half):
    """SCENE, or for a panel off its tile the clearest Sentinel-2 L2A scene of Jul-Aug 2026 that covers the panel."""
    import planetary_computer
    import pystac_client
    from pyproj import Transformer
    from shapely.geometry import shape
    t = Transformer.from_crs(CODE, 4326, always_xy=True)
    lo0, la0 = t.transform(cx - half, cy - half); lo1, la1 = t.transform(cx + half, cy + half)
    cat = pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1", modifier=planetary_computer.sign_inplace)
    items = [i for i in cat.search(collections=["sentinel-2-l2a"], bbox=[lo0, la0, lo1, la1], datetime="2026-07-01/2026-08-31",
                                   query={"eo:cloud_cover": {"lt": 20}}).items() if shape(i.geometry).contains(box(lo0, la0, lo1, la1))]
    ids = [i.id for i in items]
    return SCENE if SCENE in ids else min(items, key=lambda i: i.properties["eo:cloud_cover"]).id


def main():
    out = sys.argv[1]
    fl = gpd.read_file(f"{D}/shapefiles/nhd.gpkg", layer="flowlines").to_crs(CODE)
    river = linemerge(unary_union(list(fl[fl.gnis_name == "Matanuska River"].geometry)))
    xy = lambda lon, lat: gpd.GeoSeries([Point(lon, lat)], crs=4326).to_crs(CODE).iloc[0]
    tip, gauge = xy(-147.7497, 61.7864), xy(-149.0730639, 61.60862507)
    main_stem = max(getattr(river, "geoms", [river]), key=lambda g: g.length)
    a, b = main_stem.project(tip), main_stem.project(gauge)
    sites = [("(a) Matanuska Glacier's tongue", (tip.x, tip.y - 800), 3000)]
    for k, f in enumerate((0.3, 0.6, 0.93)):
        p = main_stem.interpolate(a + f * (b - a))
        sites.append((f"({'bcd'[k]}) {abs(f * (b - a)) / 1000:.0f} km below the glacier", (p.x, p.y), 4000))
    fig, axes = plt.subplots(2, 2, figsize=(11, 11))
    for ax, (title, (cx, cy), half) in zip(axes.ravel(), sites):
        img = sentinel2(scene_over(cx, cy, half), cx, cy, half, CODE)
        ext = [cx - half, cx + half, cy - half, cy + half]
        ax.imshow(img, extent=ext)
        frame = box(*[ext[i] for i in (0, 2, 1, 3)])
        for g in fl[fl.gnis_name == "Matanuska River"].geometry.intersection(frame):
            for q in getattr(g, "geoms", [g]):
                if q.length > 0:
                    ax.plot(*q.xy, color="#08306b", lw=1.0, alpha=0.8)
        if title.startswith("(a)"):
            for date, col in (("2025-09-28", "#fdae61"), ("2026-08-01", "#00ffff")):
                w = water_on(f"{D}/observations/imagery/imagery_sentinel_{date}.tif", cx - half, cy - half, cx + half, cy + half)
                ax.contour(np.linspace(cx - half, cx + half, w.shape[1]), np.linspace(cy + half, cy - half, w.shape[0]), w.astype(float),
                           levels=[0.5], colors=[col], linewidths=1.0)
            ax.plot([], [], color="#fdae61", label="open water, 2025-09-28")
            ax.plot([], [], color="#00ffff", label="open water, 2026-08-01")
            from domain_config import load_config
            from add_stream_grus import gru_line
            r2 = gru_line(load_config(os.path.join(HERE, "domains/matanuska.yaml")), 2)
            ax.plot(*r2.xy, color="yellow", lw=2, ls="--", label=f"model reach R2, {r2.length / 1000:.1f} km")
            ax.legend(loc="upper right", fontsize=8)
        ax.plot([cx - half + 300, cx - half + 1300], [cy - half + 300] * 2, color="white", lw=3)
        ax.text(cx - half + 800, cy - half + 420, "1 km", color="white", ha="center", fontsize=9)
        ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3]); ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(title, fontsize=10, loc="left")
    fig.suptitle("Matanuska River on Sentinel-2, July-August 2026 (a-c 1 August); NHD Matanuska River in dark blue", fontsize=10)
    fig.tight_layout()
    fig.savefig(out, dpi=170)
    print("wrote", out)


if __name__ == "__main__":
    main()
