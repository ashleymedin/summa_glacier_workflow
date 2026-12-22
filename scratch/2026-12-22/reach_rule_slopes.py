import sys, os; sys.path.insert(0, ".")
import geopandas as gpd, numpy as np, rasterio
from shapely.ops import linemerge, unary_union
import add_stream_grus as A
from domain_config import load_config
c = load_config("domains/matanuska_valley.yaml"); crs = c["utm_crs"]; p = c["project_dir"]
dem = rasterio.open(f"{p}/attributes/elevation/dem/domain_{c['domain']}_elv.tif")
def stat(l):
    pts = [l.interpolate(f, normalized=True) for f in np.linspace(0, 1, 101)]
    z = np.array([v[0] for v in dem.sample([(q.x, q.y) for q in gpd.GeoSeries(pts, crs=crs).to_crs(dem.crs)])], float)
    return f"{l.length/1000:.1f} km, slope {(np.percentile(z,95)-np.percentile(z,5))/l.length:.4f}, mean elev {z.mean():.0f} m"
rule = {k: A.gru_line(c, k) for k in (3, 4, 5)}
big = A.ICE_REACH_KM2; A.ICE_REACH_KM2 = 1e9
for k in rule:
    print(f"R{k} rule : {stat(rule[k])}\n   named: {stat(A.gru_line(c, k))}", flush=True)
