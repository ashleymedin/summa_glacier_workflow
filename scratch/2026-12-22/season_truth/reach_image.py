#!/usr/bin/env python3
"""The channel from the lake to the gauge on Esri World Imagery at 0.6 m, with cross-section ticks every 100 m along the NHD path: reach_image.py <domain> <epsg> <from m above gauge> <to m> <out.png> [layer]."""
import io, sys, urllib.parse, urllib.request
import geopandas as gpd, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
dom, epsg, a, b, out = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
g = gpd.read_file(f"data/domain_{dom}/shapefiles/nhd.gpkg", layer="reach").to_crs(epsg).geometry[0]; L = g.length
P = np.array([g.interpolate(L - s).coords[0] for s in np.arange(a, min(b, L) + 1, 100)]); m = 80
x0, y0, x1, y1 = P[:, 0].min() - m, P[:, 1].min() - m, P[:, 0].max() + m, P[:, 1].max() + m; r = 0.6
w, h = int((x1 - x0) / r), int((y1 - y0) / r); s = max(1, w / 4000, h / 4000)
q = urllib.parse.urlencode({"bbox": f"{x0},{y0},{x1},{y1}", "bboxSR": epsg, "imageSR": epsg, "size": f"{int(w / s)},{int(h / s)}", "format": "png", "f": "image"})
im = np.array(Image.open(io.BytesIO(urllib.request.urlopen("https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?" + q, timeout=120).read())).convert("RGB"))
f, ax = plt.subplots(figsize=(14, 14 * h / w)); ax.imshow(im, extent=(x0, x1, y0, y1))
for k, p in enumerate(P): ax.plot(*p, "r+", ms=6, mew=.7); ax.annotate(f"{a + 100 * k:.0f}", p, color="yellow", fontsize=8, xytext=(6, 6), textcoords="offset points")
ax.plot([x0 + 20, x0 + 70], [y0 + 15] * 2, "w-", lw=4); ax.annotate("50 m", (x0 + 25, y0 + 20), color="w"); ax.set_axis_off(); f.savefig(out, dpi=130, bbox_inches="tight", pad_inches=0)
print(L, im.shape, r * s)
