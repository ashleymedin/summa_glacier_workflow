#!/usr/bin/env python3
"""Which salcha_valley HRU each SNOTEL station falls in, or is nearest to, with the elevations.  snotel_hru.py AWDB_STATIONS_JSON"""
import glob, json, sys
import geopandas as gpd, xarray as xr
from shapely.geometry import Point
st = json.load(open(sys.argv[1]))
h = gpd.read_file(glob.glob("data/domain_SalchaValley/shapefiles/catchment/*HRU*.shp")[0]); print(h.columns.tolist())
a = xr.open_dataset("runs/salcha_general_valley/summa_inputs/attributes.nc").to_dataframe() if False else xr.open_dataset("runs/salcha_general_valley/summa_inputs/attributes.nc")
u = h.to_crs(32606)
for s in st:
    p = gpd.GeoSeries([Point(s["longitude"], s["latitude"])], crs=4326).to_crs(32606).iloc[0]
    d = u.distance(p) / 1000
    print(s["stationTriplet"], s["name"], s["latitude"], s["longitude"], "elev m", round(s["elevation"] * .3048), s.get("beginDate"))
    print(h.assign(km=d.round(2)).drop(columns="geometry").sort_values("km").head(4).to_string())
print(dict(zip(a.hruId.values.tolist(), a.elevation.values.round().tolist())))
print("vegTypeIndex", a.vegTypeIndex.values.tolist())
