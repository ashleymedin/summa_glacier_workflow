#!/bin/bash
# wolverine_general_stream rebuilt on the short mixed tundra (2f5163f, template TBLs since 30adb14), spun up, and general trial 454
# rerun on it (raw forcing: the lake and reach take the upland's snowfall multiplier, tie_open_water)
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/runs/logs/2026-12-01/setup_fan; mkdir -p $L
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || { echo "$n failed"; exit 1; }; }
step w_general_build python build_cases.py cases.yaml wolverine_general_stream
cd runs
step w_general_spinup python spinup.py wolverine_general_stream
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarWetlandFullArea scalarLakeIceThick scalarLakeLiqDepth scalarLakeWhiteIceThick; do X="$X --extra $v"; done
step w_general python rerun_trials.py wolverine_general_stream calibration_s43 454 $X --aligned --label tundra
echo "$(date +%H:%M) done"
