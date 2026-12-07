#!/bin/bash
# Finish lemon_general_grus round 11's evaluations (stopped 4 Dec; finished samples kept), on summa_r11 as calibrated.
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r11 OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
for n in calibration_r11 calibration_r11_s43; do
  python calibrate.py evaluate lemon_general_grus --name $n --ranks 2 --jobs 1 < /dev/null > logs/2026-12-03lg/evaluate_$n.log 2>&1 && echo "$n done $(date)" || echo "$n exited $? $(date)"
done
