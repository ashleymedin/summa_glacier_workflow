#!/bin/bash
# Round 11: the four paper-1 cases (wolverine_general, gulkana_general, wolverine_added_10b, gulkana_added_10b) rebuilt on the 0.5/0.05 m
# tundra (ecab47f, 6f6b53c) on conserving SUMMA multi-calib 01ed6791 (bucket heat in rock, area changes owed by the runoff), built in summa_r11.
# Each case spun up, then seed 42 (calibration_r11) and seed 43 (calibration_r11_s43), 32 x 15, 4 ranks, each evaluated; round 10 untouched.
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r11 OMPI_MCA_mpi_yield_when_idle=1
PY=/Users/amedin/miniconda3/envs/glacier/bin/python; export PY L=logs/2026-12-03r11; mkdir -p $L
C="wolverine_general gulkana_general wolverine_added_10b gulkana_added_10b"
for c in $C; do ($PY spinup.py $c > $L/spin_$c.log 2>&1 < /dev/null && touch $L/ready_$c || echo "$c spin-up failed") & done; wait
echo "spun up $(date)"
calibrate() {
  [ -e $L/ready_$1 ] || return
  case $2 in 42) n=calibration_r11;; *) n=calibration_r11_s$2;; esac
  $PY calibrate.py calibrate $1 --search domain --population 32 --generations 15 --ranks 4 --seed $2 --name $n < /dev/null > $L/calibrate_$1_$n.log 2>&1 || { echo "$1 $n calibration exited $?"; return; }
  $PY calibrate.py evaluate $1 --name $n --ranks 2 --jobs 2 < /dev/null > $L/evaluate_$1_$n.log 2>&1 || echo "$1 $n evaluation exited $?"
  echo "$1 $n done $(date)"
}
export -f calibrate
for s in 42 43; do for c in $C; do echo "$c $s"; done; done | xargs -P 2 -L 1 bash -c 'calibrate $0 $1'
echo "round 11 done $(date)"
