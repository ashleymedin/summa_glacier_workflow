#!/usr/bin/env python3
"""Channel in Wolverine's upland off the main stem: NHD's mapped streams, and the DEM's at several drainage-area thresholds; length, fall and the upland's height above the lake: channels.py."""
import geopandas as gpd, numpy as np, rasterio, glob
from rasterio.features import rasterize
from pysheds.grid import Grid
D = "data/domain_Wolverine/"; C = 32606
b = gpd.read_file(D + "shapefiles/catchment/Wolverine_HRUs_elevation.shp").to_crs(C).union_all()
f = gpd.read_file(D + "shapefiles/nhd.gpkg", layer="flowlines").to_crs(C); r = gpd.read_file(D + "shapefiles/nhd.gpkg", layer="reach").to_crs(C).union_all(); bed = gpd.read_file(D + "shapefiles/nhd.gpkg", layer="reach_bed").to_crs(C).union_all()
dem = sorted(x for x in glob.glob(D + "attributes/elevation/**/*.tif", recursive=True)); print(dem)
dem = [x for x in dem if "dem" in x.lower() and "slope" not in x and "aspect" not in x][0]
t = f"{D}attributes/glaciers/domain_Wolverine_domain_type.tif"
with rasterio.open(t) as s: T = s.read(1); Tt, Tc, Tn = s.transform, s.crs, s.nodata; print("domain types", np.unique(T, return_counts=True))
g = Grid.from_raster(dem); z = g.read_raster(dem); print(dem, z.shape, g.affine)
ft = gpd.clip(f[f.ftype == 460], b); ft = ft.assign(geometry=ft.geometry.difference(r.buffer(40).union(bed.buffer(40)))); ft = ft[~ft.is_empty].explode(index_parts=False)
print("NHD streams off the main stem and the bed path:", round(ft.length.sum()), "m")
def at(P, arr, tr, crs): x = gpd.GeoSeries(P, crs=C).to_crs(crs); c = [~tr * (q.x, q.y) for q in x]; return np.array([arr[int(j), int(i)] for i, j in c])
from shapely.geometry import Point
for q in ft.geometry:
    if q.length < 30: continue
    p = [q.interpolate(k, normalized=True) for k in np.linspace(0, 1, 21)]; e = at(p, np.asarray(z), g.affine, g.crs); ty = at(p, T, Tt, Tc); print(f"  {q.length:6.0f} m  {e.max():.0f} to {e.min():.0f} m, on ice {np.mean((ty == 2) | (ty == 3) | (ty == 4)):.2f}")
fd = g.flowdir(g.resolve_flats(g.fill_depressions(g.fill_pits(z)))); ac = np.asarray(g.accumulation(fd))
la = np.radians(60.39); dx, dy = abs(g.affine.a) * 111320 * np.cos(la), abs(g.affine.e) * 110574; cell = dx * dy
M = rasterize([(gpd.GeoSeries([b], crs=C).to_crs(g.crs).iloc[0], 1)], z.shape, transform=g.affine); main = rasterize([(gpd.GeoSeries([r.union(bed).buffer(60)], crs=C).to_crs(g.crs).iloc[0], 1)], z.shape, transform=g.affine)
from rasterio.warp import reproject, Resampling
ty = np.zeros(z.shape, "float32"); reproject(T.astype("float32"), ty, src_transform=Tt, src_crs=Tc, dst_transform=g.affine, dst_crs=g.crs, resampling=Resampling.nearest)
up = (M == 1) & (ty == 1); zz = np.asarray(z); step = {64: dy, 4: dy, 1: dx, 16: dx}; L = np.vectorize(lambda v: step.get(int(v), np.hypot(dx, dy)))(np.asarray(fd))
print("upland cells km2", up.sum() * cell / 1e6, "mean height above 430 m", (zz[up] - 430).mean())
dr = np.asarray(g.cell_slopes(z, fd))
for th in (0.02, 0.05, 0.1, 0.25):
    s = up & (main == 0) & (ac * cell / 1e6 > th); print(f"DEM channels draining > {th} km2: {L[s].sum():.0f} m, density {L[s].sum() / up.sum() / cell * 1000:.2f} km/km2, mean slope {np.average(dr[s], weights=L[s]):.3f}, mean width 0.00102*sqrt(A) {np.average(0.00101793 * np.sqrt(ac[s] * cell), weights=L[s]):.2f} m, water surface {np.sum(L[s] * 0.00101793 * np.sqrt(ac[s] * cell)):.0f} m2")
