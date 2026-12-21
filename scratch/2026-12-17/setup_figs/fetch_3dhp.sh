#!/bin/zsh
# 3DHP hydrography beside each domain's NHD (shapefiles/3dhp.gpkg), for the comparison; nhd.gpkg is not touched
cd ${0:a:h}/../../..
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH
for y in wolverine gulkana lemon_creek_grus slate_creek salcha matanuska; do
  python acquire_nhd.py domains/$y.yaml --source 3dhp && echo "$y fetched"
done
