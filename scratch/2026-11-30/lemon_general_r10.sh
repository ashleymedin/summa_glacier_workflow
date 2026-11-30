#!/bin/bash
# Lemon Creek's general setup calibrated as round 10 (32 x 15, seeds 42 then 43, 4 ranks, summa_r10) after lemon_stakes2022.sh exits;
# targets as cases.yaml: discharge, WGMS on Lemon Creek Glacier, Hugonnet on Thomas and Ptarmigan. Post-processing by hand.
cd "$(dirname "$0")/../../runs"
C=lemon_general_grus; PY=/Users/amedin/miniconda3/envs/glacier/bin/python; L=logs/2026-11-30lemon_general_r10
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r10 OMPI_MCA_mpi_yield_when_idle=1
mkdir -p $L
while pgrep -f "lemon_stakes2022.sh|lemon_post.py" > /dev/null; do sleep 300; done
echo "start $(date)"
for s in 42 43; do
  case $s in 42) n=calibration;; *) n=calibration_s$s;; esac
  $PY calibrate.py calibrate $C --search domain --population 32 --generations 15 --ranks 4 --seed $s --name $n \
    < /dev/null > $L/calibrate_$n.log 2>&1 || echo "$C $n calibration exited $?" | tee -a $L/calibrate_$n.log
done
echo "done $(date)"
