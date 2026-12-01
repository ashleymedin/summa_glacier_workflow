#!/bin/bash
# Trial 420's delta case on SUMMA under-ice (reach water gives its heat to the ice or snow over it, Ashton) and on multi-calib, as $1 = label, $2 = SUMMA dir
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$2 OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/runs/logs/2026-12-01/under_ice; mkdir -p $L; cd runs
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarLakeIceThick scalarStreamLatInflowTemp scalarStreamDepth scalarStreamVelocity; do X="$X --extra $v"; done
echo "$(date +%H:%M) $1"
python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --label $1 < /dev/null > $L/$1.log 2>&1 || echo failed
echo "$(date +%H:%M) done"
