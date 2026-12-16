"""Glaciers (RGI raster, and with advance room) that lie in more than one GRU: python check_split.py <domain dir> <name>."""
import sys, rasterio, numpy as np, geopandas as gpd
from rasterio.features import rasterize
d, n = sys.argv[1:3]
gru_shp = gpd.read_file(f'{d}/shapefiles/catchment/{n}_GRUs.shp')
for f in ('rgi_id', 'rgi_id_extend'):
    with rasterio.open(f'{d}/attributes/glaciers/domain_{n}_{f}.tif') as r:
        rgi = r.read(1); tr = r.transform; crs = r.crs
    gru = rasterize(((g, int(i)) for g, i in zip(gru_shp.to_crs(crs).geometry, gru_shp.GRU_ID)), out_shape=rgi.shape, transform=tr)
    bad = {int(i): {int(k): int(v) for k, v in zip(*np.unique(gru[rgi == i], return_counts=True)) if k > 0} for i in np.unique(rgi[rgi > 0])}
    bad = {i: v for i, v in bad.items() if len(v) > 1}
    print(f, len(bad), 'split:', bad)
