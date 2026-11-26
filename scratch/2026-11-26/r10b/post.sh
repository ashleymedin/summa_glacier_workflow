#!/bin/bash
# Round 10b post-processing (merged fronts, picks, reruns, glen factor, aligned runs, glacier change) once run.sh has evaluated both seeds.
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r10 OMPI_MCA_mpi_yield_when_idle=1
while pgrep -f "r10b/run.sh" > /dev/null; do sleep 60; done
for c in wolverine_added_10b gulkana_added_10b; do
  python ../scratch/2026-11-23/r8/post_merge.py $c 2026-11-26r10b calibration calibration_s43 --skip-evaluate > logs/2026-11-26r10b/post_driver_$c.log 2>&1 < /dev/null &
done; wait; echo "10b post done $(date)"
