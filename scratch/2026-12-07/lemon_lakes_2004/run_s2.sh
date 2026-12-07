#!/bin/bash
# Sentinel-2 open water 2017-2026 (Jul-Sep) in each of Lemon's three lake boxes, beside run.sh's Landsat 2003-13
cd "$(dirname "$0")/../../.."; PY=/Users/amedin/miniconda3/envs/glacier/bin/python; D=scratch/2026-12-07/lemon_lakes_2004
$PY acquire_lake_area.py -134.3773 58.4098 -134.3712 58.4150 2017-06-01 2026-10-31 $D/upper_s2.csv --months 7-9 > $D/upper_s2.log 2>&1 &
$PY acquire_lake_area.py -134.3781 58.4054 -134.3705 58.4096 2017-06-01 2026-10-31 $D/thomas_s2.csv --months 7-9 > $D/thomas_s2.log 2>&1 &
$PY acquire_lake_area.py -134.3853 58.4018 -134.3791 58.4054 2017-06-01 2026-10-31 $D/lower_s2.csv --months 7-9 > $D/lower_s2.log 2>&1 &
wait
