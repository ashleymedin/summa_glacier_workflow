#!/usr/bin/env python3
"""Copy a case's summa_inputs to inputs/<case> here, its start file given each domain's downslope aspect (deg E of N) and the slope of
its mean gradient (DOMnet_slope), from the domain's surface DEM; water domains are flat: patch_inputs.py <case> <domain yaml>"""
import os, shutil, sys
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(os.path.join(H, "../../..")); sys.path.insert(0, W)
import geopandas as gpd, netCDF4 as nc, numpy as np, rasterio
from rasterio import features
from domain_config import load_config
from glacier_zonal_stats import dem_slope_aspect
case, y = sys.argv[1:]; c = load_config(os.path.join(W, "domains", y)); pr, nm = c["project_dir"], c["domain"]
dem = os.path.join(pr, "attributes/elevation/dem", f"domain_{nm}_elv.tif"); z, _, aff, ts, up = dem_slope_aspect(dem)
g = gpd.read_file(os.path.join(pr, "shapefiles/catchment", c.get("catchment_shp", f"{nm}_HRUs_elevation.shp")))
with rasterio.open(dem) as d: g = g.to_crs(d.crs)
hid = features.rasterize([(p, int(h)) for p, h in zip(g.geometry, g[c.get("hru_id_column", "HRU_ID")])], out_shape=z.shape, transform=aff, fill=0)
with rasterio.open(os.path.join(pr, "attributes/glaciers", f"domain_{nm}_domain_type_extend.tif")) as d: ty = d.read(1)
good = (ts > 0) & np.isfinite(z); a = np.radians(up); east = np.where(up >= 0, ts * np.sin(a), 0); north = np.where(up >= 0, ts * np.cos(a), 0)  # up is the downslope bearing
src = os.path.join(W, "runs", case, "summa_inputs"); dst = os.path.join(H, "inputs", case); shutil.rmtree(dst, ignore_errors=True); shutil.copytree(src, dst)
cold = os.path.join(src, "coldState_cold.nc"); T = nc.Dataset(cold if os.path.exists(cold) else os.path.join(src, "coldState.nc")); types = np.ma.filled(T["domType"][0], 0).astype(int)
with nc.Dataset(os.path.join(dst, "coldState.nc"), "a") as d:
    ids = np.ma.filled(d["hruId"][:], 0).astype(int); ar = np.ma.filled(d["DOMarea"][0], 0.0); asp = np.ma.filled(d["DOMaspect"][0], -9999.0); old = asp.copy(); net = np.full(ar.shape, -9999.0)
    tid = np.ma.filled(T["hruId"][:], 0).astype(int).tolist(); assert types.shape == ar.shape and sorted(tid) == sorted(ids); types = types[[tid.index(h) for h in ids]]
    for i, h in enumerate(ids):
        for k in range(ar.shape[1]):
            t = types[i, k]
            if ar[i, k] <= 0: asp[i, k] = -9999.0; continue
            if t >= 5: asp[i, k] = net[i, k] = 0.0; continue
            m = (hid == h) & good & np.isin(ty, (2, 3) if t == 2 and 3 not in types[i] else (t,))
            if not m.any(): print(f"  {case} HRU {h} slot {k} type {t}: no cells, {ar[i, k] / 1e6:.3f} km2, flat"); asp[i, k] = -9999.0; continue
            e, n = east[m].mean(), north[m].mean(); net[i, k] = np.hypot(e, n); asp[i, k] = np.degrees(np.arctan2(e, n)) % 360
            print(f"  {case} HRU {h} type {t} {ar[i, k] / 1e6:6.2f} km2 cells {m.sum():6d} aspect {old[i, k]:7.0f} -> {asp[i, k]:4.0f}, net slope {np.degrees(np.arctan(net[i, k])):4.1f} deg")
    v = d["DOMaspect"]; v[0] = asp
    w = d.createVariable("DOMnet_slope", "f8", v.dimensions); w[0] = net
