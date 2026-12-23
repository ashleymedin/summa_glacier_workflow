"""Clear-sky direct sun on each domain against flat ground (%), WY sum and by season: mean over the DEM cells, the domain's mean slope and
circular-mean aspect as the start files hold them, and the mean of the cells' gradient vectors: slope_choice.py domains/wolverine.yaml ..."""
import sys, os, glob
W = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")); sys.path[:0] = [W, os.path.dirname(__file__)]
import numpy as np, geopandas as gpd, rasterio
from rasterio import features
from domain_config import load_config
from glacier_zonal_stats import dem_slope_aspect
src = open(os.path.join(os.path.dirname(__file__), "sun.py")).read().split("P={1")[0]
exec(src)
doys = np.arange(5, 365, 10); H = np.arange(0, 24, 1.0)
DD, HH = [x.ravel() for x in np.meshgrid(doys, H)]
SEAS = {"yr": DD > 0, "MAM": (DD > 59) & (DD <= 151), "JJA": (DD > 151) & (DD <= 243)}
def table(lat):  # daily-weighted direct sun by 2 degree slope and 10 degree aspect bin
    cz = clr(DD, HH, 1.0, 0.0, 0.0, lat)[1]; beam = 1367 * np.where(cz > 0, 0.7 ** (1 / np.maximum(cz, 0.02)) , 0)
    f = lambda s, a: np.array([(clr(DD, HH, 1.0, s, a, lat)[0] * beam)[m].sum() / (cz * beam)[m].sum() for m in SEAS.values()])
    return f
for y in sys.argv[1:]:
    c = load_config(y); pr, nm = c["project_dir"], c["domain"]
    dem = os.path.join(pr, "attributes/elevation/dem", f"domain_{nm}_elv.tif")
    z, nod, aff, ts, asp = dem_slope_aspect(dem)
    g = gpd.read_file(os.path.join(pr, "shapefiles/catchment", c.get("catchment_shp", f"{nm}_HRUs_elevation.shp")))
    with rasterio.open(dem) as d: g = g.to_crs(d.crs)
    col = c.get("hru_id_column", "HRU_ID"); hid = features.rasterize([(p, int(h)) for p, h in zip(g.geometry, g[col])], out_shape=z.shape, transform=aff, fill=0)
    tf = os.path.join(pr, "attributes/glaciers", f"domain_{nm}_domain_type_extend.tif")
    ty = rasterio.open(tf).read(1) if os.path.exists(tf) else np.ones(z.shape, int)
    print("##", nm); f = table(np.degrees(np.radians(g.to_crs(4326).geometry.centroid.y.mean())))
    B = np.array([[f(s, a) for a in range(0, 360, 10)] for s in range(0, 81, 2)])
    for h in sorted(set(hid.ravel()) - {0}):
        for t in (1, 2, 3, 4):
            m = (hid == h) & (ty == t) & (ts > 0) & (asp >= 0)
            if m.sum() < 30: continue
            s = np.degrees(np.arctan(ts[m])); a = asp[m]
            cells = B[np.rint(s / 2).astype(int), np.rint(a / 10).astype(int) % 36].mean(0)
            gx, gy = (ts[m] * np.sin(r(a))).mean(), (ts[m] * np.cos(r(a))).mean(); vs = np.degrees(np.arctan(np.hypot(gx, gy))); va = np.degrees(np.arctan2(gx, gy)) % 360
            ca = np.degrees(np.arctan2(np.sin(r(a)).mean(), np.cos(r(a)).mean())) % 360; ms = np.degrees(np.arctan(ts[m].mean()))
            p = lambda x: " ".join(f"{100*(v-1):6.1f}" for v in x)
            print(f"{h:>4} type {t} n {m.sum():6d} mean slp {ms:3.0f} az {ca:4.0f} | vector slp {vs:3.0f} az {va:4.0f} || yr/MAM/JJA cells {p(cells)} | mean {p(f(ms, ca))} | vector {p(f(vs, va))}")
