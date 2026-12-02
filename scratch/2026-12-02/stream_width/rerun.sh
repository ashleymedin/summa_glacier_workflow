#!/bin/bash
# run.sh's reruns alone, on its spun-up cases (rerun_trials refuses scalarSWE as an extra: it is a default output)
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/logs/2026-12-02/stream_width
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || { echo "$n failed"; return 1; }; }
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamWetFrac scalarWetlandFullArea scalarLakeIceThick scalarLakeWhiteIceThick scalarSnowDepth; do X="$X --extra $v"; done
for c in "$@"; do case $c in
  w) step w python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --label delta_width & ;;
  g) step g python rerun_trials.py gulkana_stream calibration_final 440 $X --label fan_width & ;;
  wg) step wg python rerun_trials.py wolverine_general_stream calibration_s43 454 $X --aligned --label delta_width & ;;
  gg) step gg python rerun_trials.py gulkana_general_stream calibration_s43 465 $X --aligned --label fan_width & ;;
esac; done; wait; echo "$(date +%H:%M) done"
