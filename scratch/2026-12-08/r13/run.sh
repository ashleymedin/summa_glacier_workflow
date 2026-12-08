#!/bin/bash
# Round 13: the upland's rain (precipMultip@upland) and snow (frozenPrecipMultip@upland, its ratio to rain) searched apart
# (upland_precip: split; rain 0.8-1.25 on the gauge-corrected precipitation of Wolverine and Gulkana added-data, 0.2-2 on raw ERA5),
# as round 12's single multiplier on both doubled Wolverine's autumn baseflow. Same build and binary as round 12 (summa_r12), so the
# paper cases are not spun up again; Lemon general (built on summa_r11) is spun up once its round-11 evaluation has ended. Seeds 42
# (calibration_r13) and 43 (calibration_r13_s43), 32 x 15, 4 ranks, two searches at a time, each evaluated. Slate joins after its
# G1 corridor fix and rebuild.
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12 OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
PY=/Users/amedin/miniconda3/envs/glacier/bin/python; export PY L=logs/2026-12-08r13; mkdir -p $L
for c in wolverine_general gulkana_general wolverine_added_10b gulkana_added_10b lemon_grus_snow; do touch $L/ready_$c; done
( while pgrep -f "calibrate.py evaluate lemon_general_grus" > /dev/null; do sleep 300; done
  $PY spinup.py lemon_general_grus > $L/spin_lemon_general_grus.log 2>&1 < /dev/null && touch $L/ready_lemon_general_grus || echo "lemon_general_grus spin-up failed" ) &
calibrate() {
  while [ ! -e $L/ready_$1 ]; do sleep 300; done
  case $2 in 42) n=calibration_r13;; *) n=calibration_r13_s$2;; esac
  $PY calibrate.py calibrate $1 --search domain --population 32 --generations 15 --ranks 4 --seed $2 --name $n < /dev/null > $L/calibrate_$1_$n.log 2>&1 || { echo "$1 $n calibration exited $?"; return; }
  $PY calibrate.py evaluate $1 --name $n --ranks 2 --jobs 2 < /dev/null > $L/evaluate_$1_$n.log 2>&1 || echo "$1 $n evaluation exited $?"
  echo "$1 $n done $(date)"
}
export -f calibrate
for s in 42 43; do for c in wolverine_added_10b wolverine_general gulkana_added_10b gulkana_general lemon_grus_snow lemon_general_grus; do echo "$c $s"; done; done | xargs -P 2 -L 1 bash -c 'calibrate $0 $1'
wait
echo "round 13 done $(date)"
