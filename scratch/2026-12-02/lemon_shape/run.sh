#!/bin/bash
# Lemon trial 458 (width run inputs) with the groundwater reaching the reach at the soil base (soilBase), and at the annual-mean air temperature (C_ATGW 0)
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/logs/2026-12-02/lemon_shape; mkdir -p $L; c=lemon_stream_grus
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamInflow scalarLakeIceThick scalarWetlandFullArea averageRoutedRunoffTemp \
  averageRoutedRunoff scalarSnowDepth scalarStreamWetFrac scalarStreamFrictionHeat scalarAirTempWindow; do X="$X --extra $v"; done
d=$c/summa_inputs_gwsoilBase; rm -rf $d; cp -R $c/summa_inputs $d
sed -i '' "s/^gwTemp  *airTemp /gwTemp                          soilBase /" $d/modelDecisions.txt; grep -q "^gwTemp  *soilBase" $d/modelDecisions.txt || exit 1
d=$c/summa_inputs_atgw0; rm -rf $d; cp -R $c/summa_inputs $d
sed -i '' "s/^C_ATGW  *|  *0.5000 |/C_ATGW                    |       0.0000 |/" $d/basinParamInfo.txt; grep -q "^C_ATGW  *|  *0.0000" $d/basinParamInfo.txt || exit 1
r() { lab=$1; python rerun_trials.py $c calibration_snow 458 --inputs $c/summa_inputs_$lab $X --label $lab < /dev/null > $L/$lab.log 2>&1; echo "$(date +%H:%M) $lab $?"; }
r gwsoilBase & r atgw0 & wait; echo "$(date +%H:%M) done"
