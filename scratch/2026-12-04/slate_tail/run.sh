#!/bin/bash
# Slate's Aug-Sep 2026: polls NCAR weekly (single levels must come from NCAR, its 10 m wind and 2 m air as the rest of raw_data_ncar);
# pressure levels from NCAR too, or from the CDS once Lemon's CDS download (retry.sh, pid $1) has ended. Downloads only: extending the
# case to Sep 2026 (remap, wet days, rebuild) is left for when no Slate search runs.
cd "$(dirname "$0")/../../.."; P=/Users/amedin/miniconda3/envs/glacier/bin/python; F=data/domain_SlateCreek/forcing; L=$F/logs
missing() {
  for m in 202608 202609; do [ -e $F/raw_data_ncar/domain_SlateCreek_ERA5_merged_$m.nc ] || echo s$m; done
  [ -e $F/raw_levels/domain_SlateCreek_ERA5_levels_202609.nc ] || echo l202609
}
while [ -n "$(missing)" ]; do
  echo "$(date '+%m-%d %H:%M') missing $(missing | tr '\n' ' ')"
  missing | grep -q ^s && $P acquire_era5.py 2026-08 2026-09 domains/slate_creek.yaml --source ncar --workers 1 --out $F/raw_data_ncar >> $L/era5_ncar_tail.log 2>&1 < /dev/null
  if missing | grep -q ^l; then
    $P acquire_era5_levels.py 2026-09 2026-09 domains/slate_creek.yaml --workers 1 >> $L/levels_tail.log 2>&1 < /dev/null
    { [ -z "$1" ] || ! kill -0 $1 2>/dev/null; } && missing | grep -q ^l && caffeinate -ims $P acquire_era5_levels.py 2026-09 2026-09 domains/slate_creek.yaml --source cds >> $L/levels_tail.log 2>&1 < /dev/null
  fi
  [ -n "$(missing)" ] && sleep 604800
done
echo "done $(date)"
