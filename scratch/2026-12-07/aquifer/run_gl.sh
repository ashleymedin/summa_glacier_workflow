#!/bin/bash
# Gulkana and Lemon stream searches with the aquifer freed, as run.sh's Wolverine one: Gulkana at round 12's 444 over the full
# calibration years (its water temperature is WY2006 only), Lemon at the added-data 342 (lemon_grus_snow calibration_pm_s43);
# started when the Lemon evaluations free their cores, then evaluated; summa_r12.
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12
caffeinate -ims -w $$ & disown
L=../scratch/2026-12-07/aquifer
while pgrep -f "calibrate.py evaluate lemon" > /dev/null; do sleep 60; done
step() { n=$1; shift; echo "$(date '+%m-%d %H:%M') $n"; "$@" < /dev/null > $L/$n.log 2>&1 && echo "$(date '+%m-%d %H:%M') $n done" || { echo "$(date '+%m-%d %H:%M') $n failed"; return 1; }; }
F="--search stream --population 16 --generations 10 --ranks 3 --free aquiferBaseflowRate aquiferBaseflowExp --name stream_r12aq"
( step search_g python calibrate.py calibrate gulkana_stream $F --pin-trial pin_r12:444 \
  && step evaluate_g python calibrate.py evaluate gulkana_stream --name stream_r12aq --ranks 1 --jobs 3 ) &
( step search_l python calibrate.py calibrate lemon_stream_grus $F --pin-trial calibration_pm_s43:342 \
  && step evaluate_l python calibrate.py evaluate lemon_stream_grus --name stream_r12aq --ranks 1 --jobs 3 ) &
wait; echo "done $(date)"
