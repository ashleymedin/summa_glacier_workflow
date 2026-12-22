#!/bin/bash
#SBATCH -J era5-levels
#SBATCH -A ees250064
#SBATCH -p shared
#SBATCH -N 1
#SBATCH -n 64
#SBATCH -t 10:00:00
#SBATCH -o levels_aws_%j.log
# ERA5 pressure levels of Salcha and Matanuska from NCAR's files on AWS (about 38 GB read a month); months on disk are skipped, so resubmit to go on.
cd /anvil/scratch/x-avanb/era5_aws || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for i in $(seq 1 10); do
  echo "$(date '+%m-%d %H:%M') pass $i"
  ./env/bin/python -u acquire_era5_levels.py 2004-10 2026-09 domains/salcha.yaml domains/matanuska.yaml --source aws --workers 48 && { echo done; exit 0; }
  sleep 60
done
exit 1
