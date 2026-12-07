#!/bin/bash
# The upper lake's box over the whole Landsat record (Jul-Sep 2003-2026): did it grow, and when (Sheik et al. 2015 show it a delta in 2012)?
cd "$(dirname "$0")/../../.."; D=scratch/2026-12-07/lemon_lakes_2004
/Users/amedin/miniconda3/envs/glacier/bin/python acquire_lake_area.py -134.3773 58.4098 -134.3712 58.4150 2003-06-01 2026-10-31 $D/upper_landsat_all.csv --source landsat --months 7-9 > $D/upper_landsat_all.log 2>&1
