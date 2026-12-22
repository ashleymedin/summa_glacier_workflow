#!/bin/sh
# Forcing remap and cold state of the Salcha and Matanuska valley domains, once their NCAR ERA5 is in.
cd "$(dirname "$0")/../.." && export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH
for y in salcha matanuska; do
  python setup_glacier_domain.py domains/${y}_valley.yaml --steps era5 coldstate > scratch/2026-12-22/forcing_$y.log 2>&1
  echo "$(date '+%m-%d %H:%M') $y exit $?"
done
