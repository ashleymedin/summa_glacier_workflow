"""Is the workflow's aspect the downslope direction? Synthetic planes, then real ice against RGI's own aspect."""
import sys, os, glob, tempfile
W = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")); sys.path.insert(0, W)
import numpy as np, rasterio, geopandas as gpd, warnings; warnings.filterwarnings("ignore")
from rasterio.transform import from_origin
from glacier_zonal_stats import dem_slope_aspect
yy, xx = np.mgrid[0:20, 0:20] * 100.0
for name, z, true in (("falls to the south", 5000 - 0.2 * yy, 180), ("falls to the north", 1000 + 0.2 * yy, 0), ("falls to the east", 5000 - 0.2 * xx, 90), ("falls to the west", 1000 + 0.2 * xx, 270)):
    p = os.path.join(tempfile.mkdtemp(), "t.tif")
    with rasterio.open(p, "w", driver="GTiff", height=20, width=20, count=1, dtype="float64", crs="EPSG:32606", transform=from_origin(5e5, 7e6, 100, 100), nodata=-9999.) as d: d.write(z, 1)
    print(f"plane that {name}: true {true}, workflow {dem_slope_aspect(p)[4][10,10]:.0f}")
for dom in ("Wolverine", "Gulkana", "LemonCreek", "Matanuska"):
    dem = f"data/domain_{dom}/attributes/elevation/dem/domain_{dom}_elv.tif"; ty = f"data/domain_{dom}/attributes/glaciers/domain_{dom}_domain_type_extend.tif"
    if not (os.path.exists(dem) and os.path.exists(ty)): print(dom, "no files"); continue
    z, _, aff, ts, a = dem_slope_aspect(dem); t = rasterio.open(ty).read(1); m = np.isin(t, (2, 3)) & (a >= 0) & (ts > 0)
    r = np.radians(a[m]); mean = np.degrees(np.arctan2((ts[m] * np.sin(r)).mean(), (ts[m] * np.cos(r)).mean())) % 360
    row, col = np.where(np.isin(t, (2, 3))); e = z[row, col]; lo, hi = e < np.percentile(e, 10), e > np.percentile(e, 90)
    dn, de = -(row[lo].mean() - row[hi].mean()) * abs(aff[4]), (col[lo].mean() - col[hi].mean()) * abs(aff[0]) * np.cos(np.radians(61))
    print(f"{dom}: workflow ice aspect {mean:.0f}; top of the ice to its terminus {np.degrees(np.arctan2(de, dn)) % 360:.0f}; raster north-up {aff[4] < 0}")
fs = glob.glob("data/**/*[rR][gG][iI]*.shp", recursive=True) + glob.glob("data/**/*[rR][gG][iI]*.gpkg", recursive=True)
for f in fs[:12]:
    g = gpd.read_file(f); c = [x for x in g.columns if x.lower() in ("aspect", "aspect_deg", "name", "glac_name", "area", "area_km2")]
    print(f, g[c].sort_values(c[0]).head(4).to_string() if len(g) < 60 else (len(g), c))
