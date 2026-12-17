#!/usr/bin/env python3
"""HRU classes filled, one panel per domain YAML: elevation bands, or valley floor / upland / alpine (make_hrus.py hru_valley),
with the GRUs, each GRU's reach and the gauge.

    python scratch/2026-12-17/setup_figs/plot_hru_classes.py OUT.png domains/slate_creek.yaml domains/slate_creek_valley.yaml
"""
import glob
import os
import sys

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio
from matplotlib.colors import LightSource
from matplotlib.patches import Patch
from shapely.geometry import Point

HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, HERE)
from add_stream_grus import gru_line  # noqa: E402
from domain_config import load_config  # noqa: E402

BANDS = ["#c7e9c0", "#74c476", "#238b45", "#00441b", "#00290f"]  # low to high
VALLEY = ["#d8b365", "#a1d99b", "#bdbdbd", "#969696", "#737373"]  # valley floor, upland, alpine bands low to high


def panel(ax, path, letter):
    c = load_config(path)
    p, n, crs = c["project_dir"], c["domain"], c["utm_crs"]
    h = gpd.read_file(f"{p}/shapefiles/catchment/{n}_HRUs_elevation.shp").to_crs(crs)
    g = gpd.read_file(f"{p}/shapefiles/catchment/{n}_GRUs.shp").to_crs(crs)
    with rasterio.open(f"{p}/attributes/elevation/dem/{'domain_' + n}_glacier_elv_utm.tif") as s:
        dem = s.read(1, masked=True).filled(np.nan).astype(float); tr = s.transform
    ext = (tr.c, tr.c + tr.a * dem.shape[1], tr.f + tr.e * dem.shape[0], tr.f)
    ax.imshow(LightSource(315, 40).hillshade(np.where(np.isfinite(dem), dem, np.nanmin(dem)), vert_exag=2, dx=abs(tr.a), dy=abs(tr.e)),
              cmap="gray", vmin=-0.3, vmax=1.2, extent=ext, zorder=0)
    valley = bool(c.get("hru_valley"))
    e = c["hru_bands"]
    band_labels = [f"below {e[0]} m"] + [f"{a}-{b} m" for a, b in zip(e, e[1:])] + [f"above {e[-1]} m"]
    style = {}  # elevClass: (colour, label)
    if valley:
        v = c["hru_valley"]; above = [x for x in e if x > v["alpine"]]
        alp = [f"alpine above {v['alpine']} m"] if not above else \
              [f"alpine {lo}-{hi} m" for lo, hi in zip([v["alpine"]] + above, above)] + [f"alpine above {above[-1]} m"]
        for k, lab in enumerate([f"valley floor (within {v['hand']} m of a stream draining {v.get('stream_km2', 5)} km$^2$)",
                                 f"upland below {v['alpine']} m"] + alp, start=1):
            style[k] = (VALLEY[k - 1], lab)
        for k, lab in enumerate(band_labels, start=1):
            style[10 + k] = (BANDS[k - 1], f"{lab} (bands kept: GRU {', '.join(map(str, v.get('keep_bands', [])))})")
    else:
        for k, lab in enumerate(band_labels, start=1):
            style[k] = (BANDS[k - 1], lab)
    h.plot(ax=ax, color=[style[int(k)][0] for k in h.elevClass], alpha=0.8, linewidth=0, zorder=1)
    g.boundary.plot(ax=ax, color="black", linewidth=1.0, zorder=3)
    for k in range(1, len(c["grus"]) + 1):
        line = gru_line(c, k)
        for part in getattr(line, "geoms", [line]):
            ax.plot(*part.xy, color="#08306b", lw=2.2, zorder=4)
        mid = line.interpolate(0.35, normalized=True)
        ax.annotate(f"R{k}", (mid.x, mid.y), fontsize=7, color="#08306b", fontweight="bold", zorder=5,
                    bbox=dict(fc="white", ec="none", alpha=0.7, pad=0.5))
    for r in g.itertuples():
        q = r.geometry.representative_point()
        ax.annotate(f"G{r.GRU_ID}", (q.x, q.y), fontsize=9, fontweight="bold", ha="center", zorder=5,
                    bbox=dict(fc="white", ec="none", alpha=0.7, pad=1))
    lat, lon = (float(v) for v in c["pour_point"].split("/"))
    gx, gy = gpd.GeoSeries([Point(lon, lat)], crs=4326).to_crs(crs).iloc[0].coords[0]
    ax.plot(gx, gy, marker="^", ms=10, mfc="red", mec="white", ls="none", zorder=6)
    x0, y0, x1, y1 = g.total_bounds; pad = 0.04 * max(x1 - x0, y1 - y0)
    ax.set_xlim(x0 - pad, x1 + pad); ax.set_ylim(y0 - pad, y1 + pad); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([]); ax.set_xlabel(""); ax.set_ylabel("")
    title = "valley floor, upland and alpine" if valley else "elevation bands"
    area = {int(k): h[h.elevClass == k].area.sum() / h.area.sum() for k in sorted(h.elevClass.unique())}
    ax.legend(handles=[Patch(fc=style[k][0], alpha=0.8, label=f"{style[k][1]}, {100 * area[k]:.0f}%") for k in area],
              loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=2, fontsize=7, frameon=False)
    ax.set_title(f"({letter}) {title}", fontsize=10, loc="left")


def main():
    out, paths = sys.argv[1], sys.argv[2:]
    fig, axes = plt.subplots(1, len(paths), figsize=(6.2 * len(paths), 6.0))
    for k, (ax, path) in enumerate(zip(np.atleast_1d(axes), paths)):
        panel(ax, path, "abcd"[k])
    fig.tight_layout()
    fig.savefig(out, dpi=200)
    print("wrote", out)


if __name__ == "__main__":
    main()
