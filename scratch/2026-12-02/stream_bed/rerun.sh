#!/bin/bash
# the figure trials of run.sh again, on the cases it built and spun up
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/logs/2026-12-02/stream_bed
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamWetFrac scalarWetlandFullArea scalarLakeIceThick scalarLakeWhiteIceThick scalarSnowDepth; do X="$X --extra $v"; done
r() { n=$1; shift; python rerun_trials.py "$@" $X < /dev/null > $L/$n.log 2>&1; echo "$(date +%H:%M) $n $?"; }
r w wolverine_stream_delta calibration_final 420 --label bed &
r g gulkana_stream calibration_final 440 --label bed &
r wg wolverine_general_stream calibration_s43 454 --aligned --label bed &
r gg gulkana_general_stream calibration_s43 465 --aligned --label bed &
wait; echo "$(date +%H:%M) done"
