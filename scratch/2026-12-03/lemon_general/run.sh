#!/bin/bash
# lemon_general_grus (global data only: raw ERA5 with CHELSA) rebuilt on the 0.5/0.05 m tundra with hyporhTdyn bedStore, on conserving
# SUMMA multi-calib 01ed6791 (summa_r11), as round 11's general cases: spun up now, then after round 11 (xargs pid $1) ends,
# seeds 42 (calibration_r11) and 43 (calibration_r11_s43) side by side, 32 x 15, 4 ranks each, each evaluated.
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r11 OMPI_MCA_mpi_yield_when_idle=1
PY=/Users/amedin/miniconda3/envs/glacier/bin/python; export PY L=logs/2026-12-03lg; mkdir -p $L; c=lemon_general_grus
echo "start $(date)"
nice -n 5 $PY spinup.py $c > $L/spinup.log 2>&1 < /dev/null || { echo "spin-up failed $(date)"; exit 1; }
echo "spun up $(date)"
[ -n "$1" ] && while kill -0 $1 2>/dev/null; do sleep 120; done
echo "round 11 finished, calibrating $(date)"
calibrate() {
  case $1 in 42) n=calibration_r11;; *) n=calibration_r11_s$1;; esac
  $PY calibrate.py calibrate $c --search domain --population 32 --generations 15 --ranks 4 --seed $1 --name $n < /dev/null > $L/calibrate_$n.log 2>&1 || { echo "$n calibration exited $?"; return; }
  $PY calibrate.py evaluate $c --name $n --ranks 2 --jobs 2 < /dev/null > $L/evaluate_$n.log 2>&1 || echo "$n evaluation exited $?"
  echo "$n done $(date)"
}
export -f calibrate; export c
printf '42\n43\n' | xargs -P 2 -L 1 bash -c 'calibrate $0'
echo "lemon_general_grus done $(date)"
