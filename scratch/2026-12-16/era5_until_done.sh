#!/bin/sh
# Fetch a domain's raw ERA5 from NCAR (single levels, then pressure levels), pass after pass, until every month NCAR has is in.
# NCAR's THREDDS refuses reads when busy ("max connections reached") and acquire_era5*.py stop at a month that fails 6 tries.
#   caffeinate -ims scratch/2026-12-16/era5_until_done.sh salcha Salcha
set -u
yaml=domains/$1.yaml; dom=data/domain_$2/forcing; logs=$dom/logs
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH
cd "$(dirname "$0")/../.." && mkdir -p "$logs"
want=262                                              # Oct 2004 - Jul 2026; Aug-Sep 2026 are not at NCAR yet
for step in era5 levels; do
  for i in $(seq 1 150); do
    if [ $step = era5 ]; then python ./acquire_era5.py 2004-10 2026-09 "$yaml" --source ncar --workers 1 >> "$logs/era5_ncar.log" 2>&1; d=$dom/raw_data_ncar
    else python ./acquire_era5_levels.py 2004-10 2026-09 "$yaml" --workers 1 >> "$logs/levels_ncar.log" 2>&1; d=$dom/raw_levels; fi
    n=$(ls "$d" 2>/dev/null | grep -c "_20[0-9][0-9][0-9][0-9].nc")
    echo "$(date '+%m-%d %H:%M') $step pass $i: $n of $want months" >> "$logs/era5_passes.log"
    [ "$n" -ge "$want" ] && break
    sleep 600
  done
done
