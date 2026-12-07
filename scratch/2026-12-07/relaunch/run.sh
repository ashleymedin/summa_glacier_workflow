#!/bin/bash
# Relaunch after the 5 Dec failures: the two pinned stream searches (cases already built and spun up, pins in place) and the
# two Lemon evaluations (finished samples kept), on summa_r12.
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12 OMPI_MCA_mpi_yield_when_idle=1
L=logs/2026-12-04streams; P=logs/2026-12-04pm
caffeinate -ims -w $$ & disown
step() { n=$1; log=$2; shift 2; echo "$(date '+%m-%d %H:%M') $n"; "$@" < /dev/null > $log 2>&1 && echo "$(date '+%m-%d %H:%M') $n done" || echo "$(date '+%m-%d %H:%M') $n failed"; }
(step search_w $L/search_wolverine_stream_delta.log python calibrate.py calibrate wolverine_stream_delta --search stream --population 12 --generations 8 --ranks 3 --pin-trial pin_r12:457 --name stream_r12 \
  && step evaluate_w $L/evaluate_w.log python calibrate.py evaluate wolverine_stream_delta --name stream_r12 --ranks 2 --jobs 2) &
step search_g $L/search_gulkana_stream.log python calibrate.py calibrate gulkana_stream --search stream --population 12 --generations 8 --ranks 3 --pin-trial pin_r12:444 --name stream_r12 --cal-end 2006-09-30 &
(step eval_pm_s43 $P/evaluate_calibration_pm_s43.log python calibrate.py evaluate lemon_grus_snow --name calibration_pm_s43 --ranks 2 --jobs 1
 step eval_pm $P/evaluate_calibration_pm.log python calibrate.py evaluate lemon_grus_snow --name calibration_pm --ranks 2 --jobs 1) &
wait
echo "relaunch done $(date)"
