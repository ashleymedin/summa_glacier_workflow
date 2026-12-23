#!/usr/bin/env python3
"""Write each domain's downslope aspect (DOMaspect, deg E of N, due north 360) and the slope of its mean gradient (DOMnet_slope) into
start files already built, from the domain's surface DEM and type raster as glacier_zonal_stats.py and glacier_cold_state.py do.

Water domains are flat (0). A spun-up state keeps no domType, so its types come from coldState_cold.nc or --types. Land the
shapefile does not have (a tributary's, cut from an HRU) takes the aspect of the HRU whose tan slope it copied; without one, or in the
other part of a merged case, it is left alone, and listed unless --shift.

    ./start_aspect.py domains/wolverine.yaml runs/wolverine_added_10b/summa_inputs/coldState{,_cold}.nc
    ./start_aspect.py domains/wolverine_general.yaml <merged>/coldState.nc --shift 4   # its HRU 5 is the domain's HRU 1
"""
import argparse
import os

import geopandas as gpd
import netCDF4 as nc4
import numpy as np
import rasterio
from rasterio import features

from domain_config import load_config
from glacier_zonal_stats import bearing, dem_slope_aspect

p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
p.add_argument("config", help="domain YAML in domains/")
p.add_argument("files", nargs="+", help="start files to change in place")
p.add_argument("--shift", type=int, default=0, help="the file's HRU id minus the domain's, for a merged case")
p.add_argument("--types", help="start file whose domType to use")
a = p.parse_args()
c = load_config(a.config)
project, name = c["project_dir"], c["domain"]
dem = os.path.join(project, "attributes/elevation/dem", f"domain_{name}_elv.tif")
z, _, affine, tan_slope, aspect = dem_slope_aspect(dem)
shp = gpd.read_file(os.path.join(project, "shapefiles/catchment", c.get("catchment_shp", f"{name}_HRUs_elevation.shp")))
ids = shp[c.get("hru_id_column", "HRU_ID")].astype(int)
with rasterio.open(dem) as src:
    polygons = shp.to_crs(src.crs).geometry
hru_of = features.rasterize(list(zip(polygons, ids)), out_shape=z.shape, transform=affine, fill=-9999, dtype="int32")
with rasterio.open(os.path.join(project, "attributes/glaciers", f"domain_{name}_domain_type_extend.tif")) as src:
    cell_type = src.read(1)
fall = [np.where(aspect >= 0, tan_slope * f(np.radians(aspect)), 0.0) for f in (np.sin, np.cos)]

for path in a.files:
    cold = os.path.join(os.path.dirname(path), "coldState_cold.nc")
    with nc4.Dataset(a.types or (cold if os.path.exists(cold) else path)) as t:
        types = np.ma.filled(t["domType"][:], 0).astype(int)
        types = dict(zip(np.asarray(t["hruId"][:]).astype(int).tolist(), types[0] if types.ndim == 3 else types))
    with nc4.Dataset(path, "a") as d:
        var = d["DOMaspect"]
        new = np.ma.filled(var[0].astype(float), -9999.0)
        net = np.ma.filled(d["DOMnet_slope"][0].astype(float), -9999.0) if "DOMnet_slope" in d.variables else \
            np.ma.filled(d["DOMtan_slope"][0].astype(float), -9999.0)
        area = np.ma.filled(d["DOMarea"][0].astype(float), 0.0)
        steep = np.ma.filled(d["DOMtan_slope"][0].astype(float), -9999.0)
        file_ids = np.asarray(d["hruId"][:]).astype(int).tolist()
        own = [i for i, h in enumerate(file_ids) if h - a.shift in set(ids)]
        changed, kept = 0, []
        for i, h in sorted(enumerate(file_ids), key=lambda x: x[0] not in own):  # the domain's own HRUs first
            for k, kind in enumerate(types[h][:new.shape[1]]):
                if kind >= 5:
                    new[i, k] = net[i, k] = 0.0
                elif kind < 1:
                    new[i, k] = net[i, k] = -9999.0
                elif i not in own:
                    donor = [j for j in own if kind == 1 and types[file_ids[j]][k] == 1 and steep[i, k] > 0 and abs(steep[j, k] / steep[i, k] - 1) < 1e-9]
                    if donor:
                        new[i, k], net[i, k] = new[donor[0], k], net[donor[0], k]
                        changed += area[i, k] > 0
                        continue
                    kept += [f"HRU {h} type {kind} at {new[i, k]:.0f}"] if area[i, k] > 0 else []
                else:
                    m = (hru_of == h - a.shift) & np.isfinite(z) & np.isin(cell_type, (2, 3) if kind == 2 and 3 not in types[h] else (kind,))
                    if m.any():
                        e, n = (f[m].mean() for f in fall)
                        new[i, k], net[i, k] = bearing(e, n), np.hypot(e, n)
                        changed += 1
                    else:
                        new[i, k] = net[i, k] = -9999.0
                        kept += [f"HRU {h} type {kind} has area but no cells, flat"] if area[i, k] > 0 else []
        var[0] = new
        if "DOMnet_slope" not in d.variables:
            v = d.createVariable("DOMnet_slope", "f8", var.dimensions, fill_value=getattr(var, "_FillValue", None))
            v.long_name = "tan slope of the mean surface gradient of the domain"
        d["DOMnet_slope"][0] = net
    print(f"{path}: {changed} domains" + ("" if a.shift or not kept else "; " + "; ".join(kept)))
