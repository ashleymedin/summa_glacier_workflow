#!/bin/bash
# Landsat open water 2003-2013 (Jul-Sep) in each of Lemon's three modelled lakes' boxes: did the upper lake exist at the 2004 start?
cd "$(dirname "$0")/../../.."; PY=/Users/amedin/miniconda3/envs/glacier/bin/python; D=scratch/2026-12-07/lemon_lakes_2004
$PY acquire_lake_area.py -134.3773 58.4098 -134.3712 58.4150 2003-06-01 2013-10-31 $D/upper.csv --source landsat --months 7-9 > $D/upper.log 2>&1 &
$PY acquire_lake_area.py -134.3781 58.4054 -134.3705 58.4096 2003-06-01 2013-10-31 $D/thomas.csv --source landsat --months 7-9 > $D/thomas.log 2>&1 &
$PY acquire_lake_area.py -134.3853 58.4018 -134.3791 58.4054 2003-06-01 2013-10-31 $D/lower.csv --source landsat --months 7-9 > $D/lower.log 2>&1 &
wait
