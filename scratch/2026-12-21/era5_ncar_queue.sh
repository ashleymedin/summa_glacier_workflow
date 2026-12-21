#!/bin/sh
# NCAR ERA5 for the breakup basins one after another, Salcha first: single levels, then pressure levels, per basin.
# Single levels go to forcing/raw_data_ncar, which the YAMLs read. Each step reruns every 10 min until NCAR's 262 months (Oct 2004 - Jul 2026) are in its folder.
#   nohup caffeinate -ims scratch/2026-12-21/era5_ncar_queue.sh > scratch/2026-12-21/era5_ncar_queue.log 2>&1 &
set -u
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH
cd "$(dirname "$0")/../.."
want=262
for b in salcha:Salcha matanuska:Matanuska; do
  yaml=domains/${b%%:*}.yaml; dom=data/domain_${b##*:}/forcing; logs=$dom/logs
  for step in era5 levels; do
    if [ $step = era5 ]; then d=$dom/raw_data_ncar; else d=$dom/raw_levels; fi
    for i in $(seq 1 400); do
      n=$(ls "$d" 2>/dev/null | grep -c "_20[0-9][0-9][0-9][0-9].nc")
      echo "$(date '+%m-%d %H:%M') ${b##*:} $step pass $i: $n of $want months"
      [ "$n" -ge "$want" ] && break
      if [ $step = era5 ]; then python ./acquire_era5.py 2004-10 2026-09 "$yaml" --source ncar --workers 1 --out "$d" >> "$logs/era5_ncar.log" 2>&1
      else python ./acquire_era5_levels.py 2004-10 2026-09 "$yaml" --source ncar --workers 1 >> "$logs/levels_ncar.log" 2>&1; fi
      sleep 600
    done
  done
done
