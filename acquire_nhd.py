#!/usr/bin/env python3
"""Fetch the USGS watershed boundaries and hydrography around a domain, for US basins, into shapefiles/nhd.gpkg.

From the National Map services (hydro.nationalmap.gov, no key), over the domain's bounding_box:

  huc12          WBD 12-digit watersheds, with `gauge` 1 on the one holding the pour point and those draining to it
  flowlines      NHD flowlines (large scale), or with --source 3dhp the 3D Hydrography Program's
  waterbodies    NHD lakes and ponds (large scale), or 3DHP's waterbodies, rivers among them

one layer each of shapefiles/nhd.gpkg, or shapefiles/3dhp.gpkg with --source 3dhp. 3DHP replaced the NHD, frozen in 2023: it carries
the NHD's lines until a watershed's are traced again from 3DEP elevation (Alaska's 5 m IfSAR), in quarterly releases. Its features keep
their own fields and get the NHD's gnis_name and ftype (460 stream, 558 artificial path, 390 lake, 436 reservoir, 378 ice mass), so the
scripts that read nhd.gpkg read either.

glacier_extend.py clips the basin it delineates on the bed to the gauge's HUC12s when the YAML sets `basin_within: huc12`, so a
glacier on the far side of a divide the bed puts in the wrong place is not taken into the basin, and plot_basin_setup.py draws
the streams and lakes. Outside the US these files are absent and the basin is the delineated one, with glaciers held by --gru-threshold of their cells in
it; README.md lists the national and global sources to use there (HydroBASINS, HydroRIVERS, HydroLAKES, Canada, Chile, Iceland).

    ./acquire_nhd.py domains/wolverine.yaml
"""

import argparse
import os

import certifi
import geopandas as gpd
import requests
from shapely.geometry import Point

from domain_config import load_config

BASE = "https://hydro.nationalmap.gov/arcgis/rest/services"
LAYERS = {"nhd": {"huc12": ("wbd", 6), "flowlines": ("nhd", 6), "waterbodies": ("nhd", 12)},
          "3dhp": {"huc12": ("wbd", 6), "flowlines": ("3DHP_all", 50), "waterbodies": ("3DHP_all", 60)}}
FTYPE = {"Channel Line": 460, "Drainageway": 460, "Waterbody Connector": 558, "Surface Connector": 558,
         "Elevation Breaching Connector": 558, "Lake": 390, "Reservoir": 436, "Ice Mass": 378, "River": 460,
         "Swamp/Marsh": 466, "Estuary": 493}  # 3DHP feature types as the NHD FType a script expects


def as_nhd(gdf):
    """3DHP features with the NHD's gnis_name and ftype beside their own fields."""
    if gdf.empty:
        return gdf.assign(gnis_name=[], ftype=[], featuretypelabel=[])
    gdf["gnis_name"] = gdf["gnisidlabel"]
    gdf["ftype"] = gdf["featuretypelabel"].map(FTYPE).fillna(-1).astype(int)
    return gdf


def query(service, layer, bbox, page=1000, tries=5):
    """The layer's features intersecting bbox (lon_min, lat_min, lon_max, lat_max), paged; a page the server times out on is asked again."""
    import time
    frames, offset = [], 0
    while True:
        params = dict(f="geojson", where="1=1", geometry=",".join(str(b) for b in bbox), geometryType="esriGeometryEnvelope",
                      inSR=4326, outSR=4326, spatialRel="esriSpatialRelIntersects", outFields="*", returnGeometry="true",
                      resultOffset=offset, resultRecordCount=page)
        for t in range(tries):
            r = requests.get(f"{BASE}/{service}/MapServer/{layer}/query", params=params, timeout=300, verify=certifi.where())
            if r.status_code not in (502, 503, 504):
                break
            time.sleep(30 * (t + 1))
        r.raise_for_status()
        features = r.json().get("features", [])
        if not features:
            break
        frames.append(gpd.GeoDataFrame.from_features(features, crs=4326))
        offset += len(features)
        if len(features) < page:
            break
    return gpd.GeoDataFrame(gpd.pd.concat(frames, ignore_index=True), crs=4326) if frames else gpd.GeoDataFrame(geometry=[], crs=4326)


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("config", help="domain YAML in domains/")
    p.add_argument("--source", choices=("nhd", "3dhp"), default="nhd", help="the hydrography: the NHD (frozen 2023) or 3DHP")
    a = p.parse_args()
    c = load_config(a.config)
    lat1, lon0, lat0, lon1 = (float(v) for v in c["bounding_box"].split("/"))
    lat, lon = (float(v) for v in c["pour_point"].split("/"))
    out = os.path.join(c["project_dir"], "shapefiles", "nhd.gpkg" if a.source == "nhd" else "3dhp.gpkg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out):
        os.remove(out)
    for name, (service, layer) in LAYERS[a.source].items():
        gdf = query(service, layer, (lon0, lat0, lon1, lat1))
        if service == "3DHP_all":
            gdf = as_nhd(gdf)
        if name == "huc12":
            up = set(gdf.huc12[[g.contains(Point(lon, lat)) for g in gdf.geometry]])
            while True:                                     # and every HUC12 upstream of it, by tohuc
                more = up | set(gdf.huc12[gdf.tohuc.isin(up)])
                if more == up:
                    break
                up = more
            gdf["gauge"] = gdf.huc12.isin(up).astype(int)
        gdf.to_file(out, layer=name, driver="GPKG")
        print(f"{name}: {len(gdf)} features -> {out}")


if __name__ == "__main__":
    main()
