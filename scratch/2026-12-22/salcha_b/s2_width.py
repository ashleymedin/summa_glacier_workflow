"""Reach-mean wetted width of the Salcha main stem from Sentinel-2 L2A (10 m), against the gauge's flow that day.

Width = water area within BUF m of the NHD Salcha River, in patches that touch the line, over the line's length, for the outlet
HUC10 (reach 10) and Flat Creek's (reach 8). Water by three rules: NDWI > 0, NDWI > 0.2, and the water share of each pixel linear in
NDWI from -0.4 (bank) to 0.4 (river). Clear scenes only (under MAXBAD of the corridor masked). Writes s2_width.csv."""
import os, sys, csv, time, numpy as np, geopandas as gpd, rasterio
from concurrent.futures import ThreadPoolExecutor
from rasterio.features import rasterize
from rasterio.windows import from_bounds
from rasterio.enums import Resampling
from scipy.ndimage import label
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); sys.path.insert(0, W)
from acquire_lake_area import SOURCES, search
BUF, MAXBAD = 150, 0.03
os.environ.update(AWS_NO_SIGN_REQUEST='YES', GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_MAX_RETRY='4', GDAL_HTTP_RETRY_DELAY='2')
p = f'{W}/data/domain_SalchaValley/shapefiles/nhd.gpkg'
fl, hu = gpd.read_file(p, layer='flowlines').to_crs(32606), gpd.read_file(p, layer='huc12').to_crs(32606)
nm = next(c for c in fl if 'gnis' in c.lower() and 'name' in c.lower()); hc = next(c for c in hu if c.lower() == 'huc12')
main = fl[fl[nm] == 'Salcha River']
REACH = {}
for r, h in ((10, '1908030508'), (8, '1908030506')):
    line = gpd.clip(main, hu[hu[hc].astype(str).str.startswith(h)].union_all()).union_all(); REACH[r] = line; print(r, f'{line.length / 1e3:.1f} km')
def one(it):
    a, out = it['assets'], []
    off = 0.0 if it['properties'].get('earthsearch:boa_offset_applied') else (a['green'].get('raster:bands') or [{}])[0].get('offset', 0.0)
    try:
        for r, line in REACH.items():
            b = line.buffer(BUF + 60).bounds
            with rasterio.open(a['green']['href']) as g, rasterio.open(a['nir']['href']) as n, rasterio.open(a['scl']['href']) as m:
                if g.crs.to_epsg() != 32606: line_, b = gpd.GeoSeries([line], crs=32606).to_crs(g.crs).iloc[0], None
                else: line_ = line
                b = line_.buffer(BUF + 60).bounds; w = from_bounds(*b, g.transform).round_offsets().round_lengths(); T = g.window_transform(w)
                s = (int(w.height), int(w.width)); G = g.read(1, window=w, boundless=True, fill_value=0, out_shape=s) ; N = n.read(1, window=w, boundless=True, fill_value=0, out_shape=s)
                S = m.read(1, window=from_bounds(*b, m.transform), boundless=True, fill_value=0, out_shape=s, resampling=Resampling.nearest)
            cor = rasterize([line_.buffer(BUF)], s, transform=T).astype(bool); core = rasterize([line_.buffer(15)], s, transform=T).astype(bool)
            bad = np.isin(S, [0, 1, 3, 8, 9, 10, 11]) | (G == 0)
            if bad[cor].mean() > MAXBAD: continue
            G, N = np.maximum(G * 1e-4 + off, 1e-4), np.maximum(N * 1e-4 + off, 1e-4); x = (G - N) / (G + N); res = []
            for t in (0.0, 0.2):
                lab, _ = label((x > t) & cor, np.ones((3, 3))); keep = np.isin(lab, np.setdiff1d(np.unique(lab[core]), [0])); res.append(keep.sum() * 100 / line_.length)
            res.append((np.clip((x + 0.4) / 0.8, 0, 1) * (cor & rasterize([line_.buffer(BUF)], s, transform=T).astype(bool)))[cor].sum() * 100 / line_.length)
            out.append((r, it['properties']['datetime'][:10], it['id'], round(float(bad[cor].mean()), 4), *[round(float(v), 2) for v in res]))
    except Exception as e: print('skipped', it['id'], repr(e)[:120])
    return out
box = gpd.GeoSeries(list(REACH.values()), crs=32606).to_crs(4326).total_bounds
def tries(y, m0, m1, n=6):
    for k in range(n):
        try: return search(SOURCES['sentinel2'], box, f'{y}-{m0}', f'{y}-{m1}', 60)
        except Exception as e:
            if k == n - 1: raise
            time.sleep(5 * 2 ** k)
items = [i for y in range(2016, 2027) for m in (('05-20', '06-30'), ('07-01', '08-10'), ('08-11', '09-25')) for i in tries(y, *m)]
print(len(items), 'scenes', flush=True)
with ThreadPoolExecutor(12) as ex: rows = [r for o in ex.map(one, items) for r in o]
with open('s2_width.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['reach', 'date', 'scene', 'bad', 'w_ndwi0', 'w_ndwi02', 'w_mix']); w.writerows(sorted(rows))
print(len(rows), 'reach-scenes kept')
