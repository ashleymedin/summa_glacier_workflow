#!/bin/bash
# Round 12: the four paper-1 cases on SUMMA multi-calib with the frozen area from the ice capping the surface (-104), runoff over
# thawed-above-frozen ground at the lowest thawed layer's temperature (-101) and the faster van Genuchten powers (-100), built in summa_r12.
# Each case spun up again, then seed 42 (calibration_r12) and seed 43 (calibration_r12_s43), 32 x 15, 4 ranks, each evaluated.
# Rounds 10 and 11 untouched. See HANDOFF_r12.md before launching (build summa_r12; the upland precipitation choice).
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12 OMPI_MCA_mpi_yield_when_idle=1
[ -x $SUMMA_DIR/bin/summa_sundials_mizuroute.exe ] && [ -x $SUMMA_DIR/bin/summa_sundials_mizuroute_opt.exe ] || { echo "build $SUMMA_DIR first"; exit 1; }
caffeinate -ims -w $$ & disown
PY=/Users/amedin/miniconda3/envs/glacier/bin/python; export PY L=logs/2026-12-04r12; mkdir -p $L
C="wolverine_general gulkana_general wolverine_added_10b gulkana_added_10b"
for c in $C; do ($PY spinup.py $c > $L/spin_$c.log 2>&1 < /dev/null && touch $L/ready_$c || echo "$c spin-up failed") & done; wait
echo "spun up $(date)"
calibrate() {
  [ -e $L/ready_$1 ] || return
  case $2 in 42) n=calibration_r12;; *) n=calibration_r12_s$2;; esac
  $PY calibrate.py calibrate $1 --search domain --population 32 --generations 15 --ranks 4 --seed $2 --name $n < /dev/null > $L/calibrate_$1_$n.log 2>&1 || { echo "$1 $n calibration exited $?"; return; }
  $PY calibrate.py evaluate $1 --name $n --ranks 2 --jobs 2 < /dev/null > $L/evaluate_$1_$n.log 2>&1 || echo "$1 $n evaluation exited $?"
  echo "$1 $n done $(date)"
}
export -f calibrate
for s in 42 43; do for c in $C; do echo "$c $s"; done; done | xargs -P 2 -L 1 bash -c 'calibrate $0 $1'
echo "round 12 done $(date)"
