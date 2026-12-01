#!/bin/bash
# Lake and reach snowfall tied to the upland's frozenPrecipMultip (they take 1.0 otherwise): general trial 454 and added-data trial 420
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/runs/logs/2026-12-01/general_stream; mkdir -p $L; cd runs
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarWetlandFullArea scalarLakeIceThick scalarLakeLiqDepth scalarLakeWhiteIceThick; do X="$X --extra $v"; done
G=$1; A=$2
python rerun_trials.py wolverine_general_stream calibration_s43 454 $X --aligned --pin frozenPrecipMultip@wetland=$G --pin frozenPrecipMultip@stream=$G --label ui_snow < /dev/null > $L/ui_snow.log 2>&1 || echo "general failed" &
python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --pin frozenPrecipMultip@wetland=$A --pin frozenPrecipMultip@stream=$A --label delta_ui_snow < /dev/null > $L/delta_ui_snow.log 2>&1 || echo "added failed" &
wait; echo "$(date +%H:%M) done"
