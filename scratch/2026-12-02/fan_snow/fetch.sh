#!/bin/bash
# snow-or-ice fraction of a 500 m box on Gulkana's fan from Sentinel-2 (2017-18 in gulkana_fan_s2.csv, May-early July 2019-26
# one file a year) and Landsat (2006), merged into fan_cover_all.csv for fan_open.py
cd "$(dirname "$0")/../../.."; PY=/Users/amedin/miniconda3/envs/glacier/bin/python; B="-145.464 63.2424 -145.454 63.2468"; D=scratch/2026-12-02/fan_snow
$PY acquire_lake_area.py $B 2016-01-01 2026-09-30 $D/gulkana_fan_s2.csv --months 4-7 --max-cloud 60   # stopped in June 2018: too slow
for y in $(seq 2019 2026); do $PY acquire_lake_area.py $B $y-05-01 $y-07-10 $D/s2_$y.csv --months 5-7 --max-cloud 50 & done; wait
$PY acquire_lake_area.py $B 2006-05-01 2006-07-15 $D/landsat_2006.csv --source landsat --months 5-7 --max-cloud 70
(head -1 $D/gulkana_fan_s2.csv; tail -q -n +2 $D/gulkana_fan_s2.csv $D/s2_20*.csv $D/landsat_2006.csv) > $D/fan_cover_all.csv
