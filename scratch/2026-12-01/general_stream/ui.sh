#!/bin/bash
# wolverine_general_stream spun up on multi-calib 8b9070dc with gwTemp airTemp, then general trial 454 rerun with the lake's ice, liquid
# depth and snow, to see why the lake stops growing from 2013 (its area update waits for no snow, no cover and no ice in the water)
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/runs/logs/2026-12-01/general_stream; mkdir -p $L; cd runs
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || echo "$n failed"; }
step spinup_ui python spinup.py wolverine_general_stream
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarWetlandFullArea scalarWetlandSediment scalarLakeIceThick scalarLakeLiqDepth scalarLakeWhiteIceThick scalarSnowDepth scalarSfcMeltPond; do X="$X --extra $v"; done
step ui python rerun_trials.py wolverine_general_stream calibration_s43 454 $X --aligned --label ui
echo "$(date +%H:%M) done"
