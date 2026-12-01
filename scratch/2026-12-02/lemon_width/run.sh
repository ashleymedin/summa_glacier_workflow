#!/bin/bash
# lemon_stream_grus rebuilt with the gauge's width exponent (0.27) and the Thomas lakes at Huggel depths, on multi-calib 91dac5da, spun up, trial 458 rerun.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/runs/logs/2026-12-02/lemon_width; mkdir -p $L
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || { echo "$n failed"; exit 1; }; }
step build python build_cases.py cases.yaml lemon_stream_grus
cd runs
step spinup python spinup.py lemon_stream_grus
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamInflow scalarLakeIceThick scalarWetlandFullArea averageRoutedRunoffTemp \
  averageRoutedRunoff scalarNetRadiation scalarSenHeatGround scalarLatHeatGround scalarGroundNetNrgFlux scalarSnowDepth scalarStreamDepth scalarStreamVelocity scalarStreamWetFrac scalarStreamFrictionHeat; do X="$X --extra $v"; done
step width python rerun_trials.py lemon_stream_grus calibration_snow 458 $X --label width
echo "$(date +%H:%M) done"
