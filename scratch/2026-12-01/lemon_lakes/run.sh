#!/bin/bash
# lemon_stream_grus rebuilt with its five lakes (cases.yaml, ad06b49) on SUMMA wetland-chain (summa_chain), spun up and trial 458 rerun;
# the one-lake inputs kept as summa_inputs_onelake.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_chain OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/runs/logs/2026-12-01/lemon_lakes; mkdir -p $L
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || { echo "$n failed"; exit 1; }; }
[ -d runs/lemon_stream_grus/summa_inputs_onelake ] || cp -R runs/lemon_stream_grus/summa_inputs runs/lemon_stream_grus/summa_inputs_onelake
step build python build_cases.py cases.yaml lemon_stream_grus
cd runs
step spinup python spinup.py lemon_stream_grus
X="--extra scalarStreamTemp --extra scalarStreamOutflow --extra scalarStreamLatInflow --extra scalarLakeIceThick --extra scalarWetlandFullArea"
step lakes python rerun_trials.py lemon_stream_grus calibration_snow 458 $X --label lakes
echo "$(date +%H:%M) done"
