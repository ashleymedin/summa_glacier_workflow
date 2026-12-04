#!/bin/bash
# Slate ERA5 months NCAR dropped on transient errors (ncar_has reads any HTTP error as "not yet"): single levels 2026-03/04 and
# pressure levels 2023-04..2024-03, one worker, retried every 10 min until every file is on disk
cd "$(dirname "$0")/../../.."; P=/Users/amedin/miniconda3/envs/glacier/bin/python; F=data/domain_SlateCreek/forcing; L=$F/logs
caffeinate -ims -w $$ & disown
missing() {
  for m in 202603 202604; do [ -e $F/raw_data_ncar/domain_SlateCreek_ERA5_merged_$m.nc ] || echo s$m; done
  for m in 202304 202305 202306 202307 202308 202309 202310 202311 202312 202401 202402 202403; do
    [ -e $F/raw_levels/domain_SlateCreek_ERA5_levels_$m.nc ] || echo l$m; done
}
while [ -n "$(missing)" ]; do
  echo "$(date '+%m-%d %H:%M') missing $(missing | tr '\n' ' ')"
  missing | grep -q ^s && $P acquire_era5.py 2026-03 2026-04 domains/slate_creek.yaml --source ncar --workers 1 --out $F/raw_data_ncar >> $L/era5_ncar_gaps.log 2>&1 < /dev/null
  missing | grep -q ^l && $P acquire_era5_levels.py 2023-04 2024-03 domains/slate_creek.yaml --workers 1 >> $L/levels_ncar_gaps.log 2>&1 < /dev/null
  [ -n "$(missing)" ] && sleep 600
done
echo "done $(date)"
