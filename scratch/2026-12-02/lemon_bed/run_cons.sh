#!/bin/bash
# lemon_stream_grus rebuilt with each glacier GRU's reach up its bed stem, gwTemp aquiferTemp and hyporhTdyn bedStore, on
# multi-calib 18b12fb5 (conserving options only) + rain-multiplier (summa_lemon b291387b); trial 458 as calibrated (cons), and with the upland
# snow at the stakes' (1.6) and rain x1.75 (cons_rain), a preview of the rain-multiplier calibration
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_lemon OMPI_MCA_mpi_yield_when_idle=1
C=lemon_stream_grus; L=$PWD/runs/logs/2026-12-02/lemon_cons; mkdir -p $L
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || { echo "$n failed"; exit 1; }; }
step build python build_cases.py cases.yaml $C
grep -q "^gwTemp  *aquiferTemp" runs/$C/summa_inputs/modelDecisions.txt && grep -q "^hyporhTdyn  *bedStore" runs/$C/summa_inputs/modelDecisions.txt || { echo "decisions not set"; exit 1; }
cd runs
step spinup python spinup.py $C
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamInflow scalarLakeIceThick scalarWetlandFullArea averageRoutedRunoffTemp \
  averageRoutedRunoff scalarSnowDepth scalarStreamWetFrac scalarStreamFrictionHeat; do X="$X --extra $v"; done
r() { lab=$1; shift; python rerun_trials.py $C calibration_snow 458 $X --label $lab "$@" < /dev/null > $L/$lab.log 2>&1; echo "$(date +%H:%M) $lab $?"; }
r cons & r cons_rain --pin frozenPrecipMultip@upland=1.6 --set liquidPrecipMultip=1.75 & wait
echo "$(date +%H:%M) done"
