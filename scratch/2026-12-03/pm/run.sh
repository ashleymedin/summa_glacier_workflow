#!/bin/bash
# precipMultip pair test (scratch/2026-12-03/HANDOFF_precip_multiplier.md): the four round-11 cases as <case>_pm (upland_precip: total) on
# summa_lemon (multi-calib 01ed6791 + precipMultip), seed 42 32 x 15 as calibration_r11, each evaluated; spun up now, searched after round 11
# (xargs pid $1) ends, generals first, each started only while fewer than 3 searches run (lemon_general_grus starts beside them).
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_lemon OMPI_MCA_mpi_yield_when_idle=1
PY=/Users/amedin/miniconda3/envs/glacier/bin/python; L=logs/2026-12-03pm; mkdir -p $L
C="wolverine_general_pm gulkana_general_pm wolverine_added_10b_pm gulkana_added_10b_pm"
echo "start $(date)"
for c in $C; do (nice -n 5 $PY spinup.py $c > $L/spin_$c.log 2>&1 < /dev/null && touch $L/ready_$c || echo "$c spin-up failed $(date)") & done; wait
echo "spun up $(date)"
[ -n "$1" ] && while kill -0 $1 2>/dev/null; do sleep 120; done
echo "round 11 finished $(date)"; sleep 300
for c in $C; do
  [ -e $L/ready_$c ] || continue
  while [ $(pgrep -f "calibrate.py calibrate" | wc -l) -ge 3 ]; do sleep 120; done
  ( $PY calibrate.py calibrate $c --search domain --population 32 --generations 15 --ranks 4 --seed 42 --name calibration_r11 < /dev/null > $L/calibrate_$c.log 2>&1 \
      && $PY calibrate.py evaluate $c --name calibration_r11 --ranks 2 --jobs 2 < /dev/null > $L/evaluate_$c.log 2>&1; echo "$c done ($?) $(date)" ) &
  echo "$c started $(date)"; sleep 180
done
wait
echo "pm pair done $(date)"
