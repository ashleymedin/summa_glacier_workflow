#!/usr/bin/env python3
"""Mapped streams off the modelled reaches, on the starting upland of each basin's GRUs: length, fall, slope and height, whether a tributary reach has something to stand for: side_channels.py."""
import glob, warnings; warnings.filterwarnings("ignore")
import geopandas as gpd, numpy as np, pyogrio, rasterio
from shapely.geometry import Point
for dom, e in (("Wolverine", 32606), ("Gulkana", 32606), ("LemonCreek_grus", 32608), ("SlateCreek", 32605)):
    D = f"data/domain_{dom}/"; nm = dom.split("_")[0]; g = glob.glob(D + "shapefiles/nhd.gpkg") or glob.glob(f"data/domain_{nm}/shapefiles/nhd.gpkg"); L = pyogrio.list_layers(g[0])[:, 0].tolist(); rd = lambda k: gpd.read_file(g[0], layer=k).to_crs(e)
    H = gpd.read_file(D + f"shapefiles/catchment/{nm}_HRUs_elevation.shp").to_crs(e); H.geometry = H.buffer(0); gc = next((c for c in H if c.upper() in ("GRU_ID", "GRUID", "GRU")), None); H["g"] = H[gc] if gc else 1
    f = rd("flowlines"); f = f[f.ftype == 460]; m = [rd(k).union_all() for k in L if k == "reach" or k.startswith("reach_bed")]; net = gpd.GeoSeries(m).union_all().buffer(40) if m else None
    t = glob.glob(D + "attributes/glaciers/*domain_type.tif"); dm = [x for x in sorted(glob.glob(D + "attributes/elevation/**/*.tif", recursive=True)) if "slope" not in x and "aspect" not in x][0]
    def at(P, p):
        with rasterio.open(p) as s: return np.array([v[0] for v in s.sample([(q.x, q.y) for q in gpd.GeoSeries(P, crs=e).to_crs(s.crs)])], float)
    for k, h in H.groupby("g"):
        b = h.union_all(); q = f.intersection(b); q = q.difference(net) if net is not None else q; q = q[~q.is_empty].explode(index_parts=False); q = q[q.length > 30]; U = []
        for z in q:
            n = max(int(z.length // 25), 2); P = [z.interpolate(i, normalized=True) for i in np.linspace(0, 1, n)]; el = at(P, dm); ty = at(P, t[0]) if t else np.ones(n); up = ty == 1; U.append((z.length * up.mean(), abs(el[0] - el[-1]) * up.mean(), el[up].mean() if up.any() else np.nan, z.length))
        U = np.array(U).reshape(-1, 4); w = U[:, 0].sum(); print(f"{dom:16s} GRU {k}: {b.area/1e6:6.1f} km2, side streams {U[:, 3].sum()/1e3:6.1f} km, on starting upland {w/1e3:6.1f} km, mean slope {U[:, 1].sum()/max(w, 1):.2f}, mean height {np.nansum(U[:, 2]*U[:, 0])/max(w, 1):.0f} m")
