#!/bin/bash
# lemon_stream_grus trial 458 on the bed-stem reaches with the friction fall over the open length (open-fall d4976a9f, merged into rain-multiplier 30405030)
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_rain OMPI_MCA_mpi_yield_when_idle=1
C=lemon_stream_grus; L=$PWD/logs/2026-12-02/lemon_bed
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamInflow scalarLakeIceThick scalarWetlandFullArea averageRoutedRunoffTemp \
  averageRoutedRunoff scalarSnowDepth scalarStreamWetFrac scalarStreamFrictionHeat; do X="$X --extra $v"; done
r() { lab=$1; shift; python rerun_trials.py $C calibration_snow 458 $X --label $lab "$@" < /dev/null > $L/$lab.log 2>&1; echo "$(date +%H:%M) $lab $?"; }
r fall & r fall_rain --pin frozenPrecipMultip@upland=1.6 --set liquidPrecipMultip=1.75 & wait
echo "$(date +%H:%M) done"
