#!/bin/bash
# MOD10A1F basin snow-covered fraction for Slate Creek, WY2005-WY2026
cd "$(dirname "$0")/../.."
~/miniconda3/envs/glacier/bin/python acquire_modis_snow.py --shapes data/domain_SlateCreek/shapefiles/catchment/SlateCreek_GRUs.shp \
  --start 2004-10-01 --end 2026-09-30 --utc-offset -9 data/domain_SlateCreek/observations/calibration/slatecreek_modis_sca.nc
