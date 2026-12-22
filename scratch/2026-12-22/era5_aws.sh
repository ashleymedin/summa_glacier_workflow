#!/bin/sh
# Single-level ERA5 of Salcha and Matanuska from NCAR's files on AWS, months FIRST..LAST, rerun until a pass ends clean (months on disk are skipped).
#   nohup caffeinate -ims scratch/2026-12-22/era5_aws.sh 2007-03 2016-12 > scratch/2026-12-22/era5_aws_a.log 2>&1 &
cd "$(dirname "$0")/../.." || exit 1
for i in $(seq 1 50); do
  echo "$(date '+%m-%d %H:%M') pass $i, $1 to $2"
  /Users/amedin/miniconda3/envs/glacier/bin/python -u ./acquire_era5.py "$1" "$2" domains/salcha.yaml domains/matanuska.yaml --source aws --folder raw_data_ncar --workers 4 && { echo "$(date '+%m-%d %H:%M') done"; exit 0; }
  sleep 120
done
exit 1
