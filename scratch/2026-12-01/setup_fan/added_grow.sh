#!/bin/bash
# the added-data stream cases with their reach growing as the ice leaves it, as on the general setup (Fig 6 draws the reach at its
# start): built from cases_grow.yaml (cases.yaml with grow on, and without the width_exp keys, so growth is the one change), spun up,
# and trials 420 and 440 rerun for Figs 2, 3, 6 and 9
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/runs/logs/2026-12-01/setup_fan; mkdir -p $L
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || { echo "$n failed"; exit 1; }; }
step grow_build python build_cases.py scratch/2026-12-01/setup_fan/cases_grow.yaml wolverine_stream_delta gulkana_stream
cd runs
step w_grow_spinup python spinup.py wolverine_stream_delta &
step g_grow_spinup python spinup.py gulkana_stream &
wait
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarWetlandFullArea scalarLakeIceThick; do X="$X --extra $v"; done
step w_grow python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --label delta_grow &
step g_grow python rerun_trials.py gulkana_stream calibration_final 440 $X --label fan_grow &
wait
echo "$(date +%H:%M) done"
