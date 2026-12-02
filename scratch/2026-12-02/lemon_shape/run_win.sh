#!/bin/bash
# Lemon trial 458 (width run inputs), groundwater at air temperature lagged by a gwTempWindow of 30 or 45 days, C_ATGW 0.5 or 1
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/logs/2026-12-02/lemon_shape; mkdir -p $L; c=lemon_stream_grus
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamInflow scalarLakeIceThick scalarWetlandFullArea averageRoutedRunoffTemp \
  averageRoutedRunoff scalarSnowDepth scalarStreamWetFrac scalarStreamFrictionHeat scalarAirTempWindow; do X="$X --extra $v"; done
mk() { lab=$1 w=$2 a=$3; d=$c/summa_inputs_$lab; rm -rf $d; cp -R $c/summa_inputs $d
  sed -i '' "s/^gwTempWindow  *|  *7.0000 |  *2.0000 |  *14.0000/gwTempWindow              |      $w.0000 |       2.0000 |     120.0000/" $d/localParamInfo.txt
  sed -i '' "s/^C_ATGW  *|  *0.5000 |/C_ATGW                    |       $a |/" $d/basinParamInfo.txt
  grep -q "^gwTempWindow  *|  *$w.0000" $d/localParamInfo.txt && grep -q "^C_ATGW  *|  *$a" $d/basinParamInfo.txt || { echo "$lab not set"; exit 1; }; }
r() { lab=$1; python rerun_trials.py $c calibration_snow 458 --inputs $c/summa_inputs_$lab $X --label $lab < /dev/null > $L/$lab.log 2>&1; echo "$(date +%H:%M) $lab $?"; }
mk win30 30 0.5000; mk win45 45 0.5000; mk win45a1 45 1.0000
r win30 & r win45 & r win45a1 & wait; echo "$(date +%H:%M) done"
