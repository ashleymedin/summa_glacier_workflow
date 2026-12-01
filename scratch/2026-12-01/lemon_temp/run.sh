#!/bin/bash
# Diagnostic reruns of lemon_stream_grus trial 458 (as lemon_stream/run.sh grow): groundwater that remembers the air for 60 days, and the lagged aquifer temperature.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_lemonstream OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/runs/logs/2026-12-01/lemon_temp; mkdir -p $L; cd runs
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || echo "$n failed"; }
X="--extra scalarStreamTemp --extra scalarStreamOutflow --extra scalarStreamLatInflow --extra scalarLakeIceThick --extra scalarWetlandFullArea"
W=lemon_stream_grus/summa_inputs_win60; rm -rf $W; cp -R lemon_stream_grus/summa_inputs $W
sed -i '' 's/^gwTempWindow .*/gwTempWindow              |      60.0000 |       2.0000 |     120.0000/' $W/localParamInfo.txt
A=lemon_stream_grus/summa_inputs_aqtemp; rm -rf $A; cp -R lemon_stream_grus/summa_inputs $A
sed -i '' -E 's/^(gwTemp +)airTemp/\1aquiferTemp/' $A/modelDecisions.txt
grep -H "^gwTempWindow" $W/localParamInfo.txt; grep -H "^gwTemp" $A/modelDecisions.txt
step win60 python rerun_trials.py lemon_stream_grus calibration_snow 458 $X --inputs $W --label win60 &
step aqtemp python rerun_trials.py lemon_stream_grus calibration_snow 458 $X --inputs $A --label aqtemp &
wait; echo "$(date +%H:%M) done"
