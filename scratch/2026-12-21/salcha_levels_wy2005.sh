#!/bin/sh
# Salcha's NCAR pressure levels for its first water year (Oct 2004 - Sep 2005), beside era5_ncar_queue.sh, so a one-year test can run early.
cd "$(dirname "$0")/../.." && export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH
for i in $(seq 1 100); do
  n=$(ls data/domain_Salcha/forcing/raw_levels | grep -c "_levels_200[45][01][0-9].nc")
  echo "$(date '+%m-%d %H:%M') pass $i: $n of 12"; [ "$n" -ge 12 ] && break
  python ./acquire_era5_levels.py 2004-10 2005-09 domains/salcha.yaml --source ncar --workers 1 >> data/domain_Salcha/forcing/logs/levels_ncar.log 2>&1
  sleep 300
done
