"""How convoluted each GRU's elevation-band HRUs are: HRU boundary length over the perimeter of a circle of the HRU's area (area-weighted
mean over the GRU's HRUs), with the GRU's glacier share (RGI raster) and relief (5th-95th percentile of the start surface)."""
import glob, numpy as np, geopandas as gpd, rasterio
from rasterio.features import geometry_mask
from domain_config import load_config
rows = []
for y in ['wolverine', 'gulkana', 'lemon_creek_grus', 'slate_creek', 'salcha', 'matanuska']:
    c = load_config(f'domains/{y}.yaml'); p, n = c['project_dir'], c['domain']
    h = gpd.read_file(f'{p}/shapefiles/catchment/{n}_HRUs_elevation.shp').to_crs(c['utm_crs'])
    h['lace'] = h.length / (2 * np.sqrt(np.pi * h.area))
    with rasterio.open(f'{p}/attributes/elevation/dem/domain_{n}_glacier_elv.tif') as s:
        dem = s.read(1).astype(float); tr = s.transform; dem[dem == s.nodata] = np.nan
    rgi = rasterio.open(f'{p}/attributes/glaciers/domain_{n}_rgi_id.tif').read(1)
    for g, part in h.groupby('GRU_ID'):
        m = geometry_mask(list(part.to_crs(4326).geometry), transform=tr, invert=True, out_shape=dem.shape)
        z = dem[m & np.isfinite(dem)]
        rows.append((y, g, round(part.area.sum() / 1e6), round((part.lace * part.area).sum() / part.area.sum(), 1),
                     round(float((rgi[m] > 0).mean()), 2), round(float(np.percentile(z, 95) - np.percentile(z, 5)))))
print(f"{'basin':18s} GRU  km2  lace  glacier  relief_m")
for r in rows: print(f'{r[0]:18s} {r[1]:3d} {r[2]:5d} {r[3]:5.1f} {r[4]:7.2f} {r[5]:7d}')
