#!/bin/bash
# lemon_grus_snow on summa_r12 (multi-calib with precipMultip, -104/-101/-100): ERA5 precipitation off the stakes, upland rain and snow
# under precipMultip@upland (upland_precip: total). Spun up now; after round 12 (pid $1) ends, seed 42 (calibration_pm) beside Slate's
# search, seed 43 (calibration_pm_s43) once fewer than 2 searches run; 32 x 15, 4 ranks each, each evaluated.
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12 OMPI_MCA_mpi_yield_when_idle=1
PY=/Users/amedin/miniconda3/envs/glacier/bin/python; export PY L=logs/2026-12-04pm; mkdir -p $L; c=lemon_grus_snow; export c
grep -q "^precipMultip " $c/summa_inputs/localParamInfo.txt || { echo "no precipMultip line"; exit 1; }
grep -q "^hyporhTdyn  *proxy" $c/summa_inputs/modelDecisions.txt && { echo "hyporhTdyn proxy left"; exit 1; }
caffeinate -ims -w $$ & disown
echo "start $(date)"
nice -n 5 $PY spinup.py $c > $L/spinup.log 2>&1 < /dev/null || { echo "spin-up failed $(date)"; exit 1; }
echo "spun up $(date)"
[ -n "$1" ] && while kill -0 $1 2>/dev/null; do sleep 120; done
echo "round 12 finished, calibrating $(date)"
calibrate() {
  case $1 in 42) n=calibration_pm;; *) n=calibration_pm_s$1; sleep 600;; esac
  while [ $(pgrep -f "calibrate.py calibrate" | wc -l) -ge 2 ]; do sleep 120; done
  touch $L/started_$n
  $PY calibrate.py calibrate $c --search domain --population 32 --generations 15 --ranks 4 --seed $1 --name $n < /dev/null > $L/calibrate_$n.log 2>&1 || { echo "$n calibration exited $?"; return; }
  $PY calibrate.py evaluate $c --name $n --ranks 2 --jobs 2 < /dev/null > $L/evaluate_$n.log 2>&1 || echo "$n evaluation exited $?"
  echo "$n done $(date)"
}
export -f calibrate
printf '42\n43\n' | xargs -P 2 -L 1 bash -c 'calibrate $0'
echo "lemon_grus_snow done $(date)"
