#!/bin/bash
# MOD10A1F snow-covered fraction over Gulkana HRU 1 (68% upland), WY2006-WY2012, to test the model's July upland melt-out
cd "$(dirname "$0")/../../.."
caffeinate -ims ~/miniconda3/envs/glacier/bin/python acquire_modis_snow.py --shapes scratch/2026-12-03/gulkana_warm/hru1.shp \
  --start 2005-10-01 --end 2012-09-30 --utc-offset -9 scratch/2026-12-03/gulkana_warm/hru1_modis_sca.nc
