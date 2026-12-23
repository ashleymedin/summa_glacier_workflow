#!/usr/bin/env python3
"""Every distinct Esri Wayback image of Lemon Creek from the gauge up to the canyon at 0.3 m, shadows stretched, with ticks each 100 m of the NHD path: wayback.py <from m> <to m> <out folder>"""
import hashlib, io, json, math, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
import geopandas as gpd, numpy as np
from PIL import Image, ImageDraw
a, b, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]; Z = 18
get = lambda u: urllib.request.urlopen(u, timeout=60).read()
C = json.loads(get("https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json")); K = sorted(C, key=lambda k: C[k]["itemTitle"])
g = gpd.read_file("data/domain_LemonCreek_grus/shapefiles/nhd.gpkg", layer="reach").to_crs(32608).geometry[0]
P = gpd.GeoSeries([g.interpolate(g.length - s) for s in np.arange(a, b + 1, 100)], crs=32608).to_crs(4326); n = 2 ** Z
px = np.array([((p.x + 180) / 360 * n * 256, (1 - math.asinh(math.tan(math.radians(p.y))) / math.pi) / 2 * n * 256) for p in P])
m = 80 / 0.316; x0, y0 = (px.min(0) - m).astype(int); x1, y1 = (px.max(0) + m).astype(int); T = [(x, y) for x in range(x0 // 256, x1 // 256 + 1) for y in range(y0 // 256, y1 // 256 + 1)]
def tile(k, x, y):
    try: return get(f"https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/{k}/{Z}/{y}/{x}")
    except Exception: return None
mid = [tuple((px[i] // 256).astype(int)) for i in (0, len(px) // 2, -1)]; seen = {}
with ThreadPoolExecutor(12) as e:
    H = list(e.map(lambda k: hashlib.md5(b"".join(tile(k, *t) or b"" for t in mid)).hexdigest(), K))
for k, h in zip(K, H): seen.setdefault(h, k)
for k in seen.values():
    with ThreadPoolExecutor(12) as e: J = list(e.map(lambda t: tile(k, *t), T))
    im = Image.new("RGB", (x1 - x0, y1 - y0))
    for (x, y), j in zip(T, J):
        if j: im.paste(Image.open(io.BytesIO(j)).convert("RGB"), (x * 256 - x0, y * 256 - y0))
    v = np.asarray(im).astype(float); lo, hi = np.percentile(v, (1, 97)); v = 255 * np.clip((v - lo) / (hi - lo), 0, 1) ** .55; im = Image.fromarray(v.astype("uint8")); d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(px - (x0, y0)): d.line([x - 6, y, x + 6, y], fill="red"); d.line([x, y - 6, x, y + 6], fill="red"); d.text((x + 8, y + 8), f"{a + 100 * i:.0f}", fill="yellow")
    d.line([20, 20, 20 + 50 / 0.316, 20], fill="white", width=5); name = C[k]["itemTitle"].split("Wayback ")[-1].rstrip(")"); im.save(f"{out}/w{a:.0f}_{name}.png"); print(name, im.size, "median brightness", np.median(np.asarray(im)))
