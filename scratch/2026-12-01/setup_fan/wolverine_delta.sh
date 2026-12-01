#!/bin/bash
# wolverine_stream_delta rebuilt on the short mixed tundra (with its pending flat_area: floor), spun up, and trial 420 rerun at the
# default C_ATGW 0.5 and at the stream search's best (stream_ui: C_ATGW 0.618, wetlandPoolCooling 2.29 K)
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/runs/logs/2026-12-01/setup_fan; mkdir -p $L
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || { echo "$n failed"; exit 1; }; }
step w_delta_build python build_cases.py cases.yaml wolverine_stream_delta
cd runs
step w_delta_spinup python spinup.py wolverine_stream_delta
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarWetlandFullArea scalarLakeIceThick; do X="$X --extra $v"; done
python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --label delta_tundra < /dev/null > $L/w_delta.log 2>&1 &
python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --set C_ATGW=0.6176 --set wetlandPoolCooling=2.288 --label delta_best < /dev/null > $L/w_best.log 2>&1 &
wait
echo "$(date +%H:%M) done"
