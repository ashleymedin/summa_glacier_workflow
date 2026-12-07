#!/usr/bin/env python3
"""Every closed basin each stream case's path crosses on its glacier-grid bed (bed_lake.py's carving), with what would let a rule
trust it: area, depth and volume; the share of its cells under the start ice; the share whose bed lies within TOL m of a real
ground DEM (Copernicus GLO-30, 2011-14), i.e. ground seen, not Millan's thickness; the late DEM's view (ArcticDEM 2020-21, or
Lemon's 2021 survey): the share of its cells outside the last survey's ice, the mean late surface less the bed there (near 0: the
bed is the ground seen; well above: the bed is too deep), and the share still a hollow below the sill on the late DEM; and the
late-summer scene's water on it.

    basins.py   (writes basins.csv beside itself)
"""
import glob, os, sys
HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, HERE)
import geopandas as gpd, netCDF4 as nc4, numpy as np, pandas as pd, rasterio, yaml
from pyproj import Transformer
from scipy.ndimage import label
from skimage.morphology import reconstruction
from bed_lake import sample
from compare_glacier_change import THICK4AREA
from domain_config import load_config
from glacier_cold_state import grid_transforms
from nhd_reach import stream_path

TOL, MIN_DEPTH, STEP = 3.0, 0.5, 5.0
LATE = {"wolverine": ("data/external/GlacierDEM/ArcticDEM_Wolverine", "Wolverine"), "gulkana": ("data/external/GlacierDEM/ArcticDEM_Gulkana", "Gulkana"),
        "lemon_creek_grus": ("data/external/GlacierDEM/JuneauIcefield_20211005_DEM", "LemonCreek")}
CASES = {"wolverine_stream_delta": ("wolverine", "data/domain_Wolverine/observations/lake_area/wolverine_lake_2026-09-22.tif"),
         "wolverine_general_stream": ("wolverine_general", "data/domain_Wolverine/observations/lake_area/wolverine_lake_2026-09-22.tif"),
         "gulkana_stream": ("gulkana", None), "gulkana_general_stream": ("gulkana_general", None),
         "lemon_stream_grus": ("lemon_creek_grus", "data/domain_LemonCreek/observations/lake_area/lemon_lakes_2026-09-12.tif")}
cop = sorted(glob.glob(os.path.join(HERE, "data", "external", "Copernicus_GLO30", "*.tif")))
rows = []
for case, (dom, scene) in CASES.items():
    c = load_config(os.path.join(HERE, "domains", f"{dom}.yaml"))
    tr, crs = grid_transforms(c["project_dir"], c["domain"], c["utm_epsg"])
    c["utm_crs"] = crs
    if c.get("grus"):
        from add_stream_grus import gru_path
        paths = [(f"R{k}", gru_path(c, k)) for k in range(1, len(c["grus"]) + 1)]
    else:
        paths = [("R", stream_path(c["project_dir"], crs))]
    inputs = os.path.join(HERE, "runs", case, "summa_inputs")
    late_dir, glacier_name = LATE[dom.replace("_general", "")]
    late = sorted(glob.glob(os.path.join(HERE, late_dir, "*.tif")))
    o = load_config(os.path.join(HERE, "domains", f"{dom.replace('_general', '')}.yaml"))
    surveys = gpd.read_file(os.path.join(HERE, o["data"]["usgs_outlines"]))
    last = surveys[surveys.Glacier.str.contains(glacier_name)].sort_values("Date").iloc[-1]
    last_ice = gpd.GeoSeries([last.geometry], crs=surveys.crs).to_crs(crs).iloc[0]
    water = None
    if scene:
        r = rasterio.open(os.path.join(HERE, scene)); water = (r.read(1) == 1, r.transform, Transformer.from_crs(crs, r.crs, always_xy=True))
    with nc4.Dataset(os.path.join(inputs, "attributes.nc")) as at, nc4.Dataset(os.path.join(inputs, "coldState.nc")) as cs:
        S0 = np.ma.filled(cs["surface_elev"][:].astype(float), np.nan)
        for name, path in paths:
            from shapely.ops import linemerge
            path = linemerge(path) if path.geom_type == "MultiLineString" else path
            xy = np.array([path.interpolate(s).coords[0] for s in np.arange(0.0, path.length, STEP)])
            lon, lat = Transformer.from_crs(crs, 4326, always_xy=True).transform(xy[:, 0], xy[:, 1])
            zpath = sample(cop, np.asarray(lon), np.asarray(lat))
            for u in range(at.dimensions["gru"].size):
                for g in range(at.dimensions["grid"].size):
                    gid, ny, nx = int(at["gridId"][g, u]), int(at["ny"][g, u]), int(at["nx"][g, u])
                    if gid <= 0:
                        continue
                    t = tr[gid]; cell = abs(t.a * t.e)
                    bed = np.ma.filled(at["bed_elev"][:ny, :nx, g, u].astype(float), np.nan)
                    col, row = (~t) * (xy[:, 0], xy[:, 1]); i, j = np.floor(col).astype(int), np.floor(row).astype(int)
                    on = (i >= 0) & (i < nx) & (j >= 0) & (j < ny) & np.isfinite(zpath)
                    if not on.any():
                        continue
                    valid = np.isfinite(bed); carved = np.where(valid, bed, -1e4)
                    np.minimum.at(carved, (j[on], i[on]), zpath[on])
                    seed = carved.copy(); seed[1:-1, 1:-1] = carved.max(); seed[~valid] = carved[~valid]
                    filled = reconstruction(seed, carved, method="erosion")
                    depth = np.where(valid, filled - carved, 0.0)
                    basins, _ = label(depth >= MIN_DEPTH)
                    jj, ii = np.mgrid[0:ny, 0:nx]
                    cx, cy = t * (ii + 0.5, jj + 0.5)
                    for k in np.unique(basins[j[on], i[on]]):
                        if k == 0:
                            continue
                        m = basins == k
                        blon, blat = Transformer.from_crs(crs, 4326, always_xy=True).transform(cx[m], cy[m])
                        ground = sample(cop, np.asarray(blon), np.asarray(blat))
                        zl = sample(late, np.asarray(blon), np.asarray(blat))
                        from shapely.geometry import Point
                        free = np.array([not last_ice.contains(Point(x, y)) for x, y in zip(cx[m], cy[m])])
                        sill = float(filled[m].max())
                        seen = free & np.isfinite(zl)
                        ice0 = (S0[:ny, :nx, g, u] - bed) > THICK4AREA
                        wet = np.nan
                        if water:
                            w, wt, T = water; wx, wy = T.transform(cx[m], cy[m]); wc, wr = (~wt) * (np.asarray(wx), np.asarray(wy))
                            wr, wc = np.floor(wr).astype(int), np.floor(wc).astype(int); ok = (wr >= 0) & (wr < w.shape[0]) & (wc >= 0) & (wc < w.shape[1])
                            wet = float(np.where(ok, w[np.clip(wr, 0, w.shape[0] - 1), np.clip(wc, 0, w.shape[1] - 1)], False).mean())
                        clon, clat = Transformer.from_crs(crs, 4326, always_xy=True).transform(cx[m].mean(), cy[m].mean())
                        rows.append(dict(case=case, path=name, grid=g, gru=u + 1, lon=round(clon, 4), lat=round(clat, 4), area_km2=round(m.sum() * cell / 1e6, 4),
                                         max_depth=round(float(depth[m].max()), 1), mean_depth=round(float(depth[m].mean()), 1),
                                         under_start_ice=round(float(ice0[m].mean()), 2),
                                         bed_seen=round(float((np.abs(bed[m] - ground) < TOL).mean()), 2),
                                         free_last=round(float(free.mean()), 2), last_survey=last.Date,
                                         late_minus_bed=round(float(np.mean(zl[seen] - bed[m][seen])), 1) if seen.any() else None,
                                         late_hollow=round(float((zl[seen] < sill - MIN_DEPTH).mean()), 2) if seen.any() else None,
                                         water_2026=None if np.isnan(wet) else round(wet, 2)))
df = pd.DataFrame(rows).drop_duplicates(subset=["case", "grid", "gru", "lon", "lat"])
df.to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "basins.csv"), index=False)
print(df[df.area_km2 >= 0.002].to_string(index=False))
