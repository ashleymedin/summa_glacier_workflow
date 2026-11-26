#!/bin/bash
# Wolverine stream trial 79 (stream_cheap_r9, lake wind and air cooling dropped) under each deep thermal option on the current
# multi-calib build (summa_perched: entry 97, groundwater at the deepest soil layer); the old rule (bedrock base) is the
# no_wind_air rerun on summa_dropair. The other options start from the spun-up state without its bedrock (strip_bedrock.py).
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_perched
H=../scratch/2026-11-26/wolv_deeptherml; I=$H/inputs
X="--extra scalarStreamTemp --extra scalarStreamOutflow --extra scalarStreamLatInflow --drop wetlandWindFactor --drop wetlandAirCooling"
for opt in none aquiferTemp airTempGW; do
  rm -rf $I/$opt; mkdir -p $I; cp -R wolverine_stream_delta/summa_inputs $I/$opt
  sed -i '' "s/^deepTherml  *bedrockLyrs/deepTherml                      $opt/" $I/$opt/modelDecisions.txt
  python $H/strip_bedrock.py wolverine_stream_delta/summa_inputs/coldState.nc $I/$opt/coldState.nc
done
grep -h "^deepTherml" $I/*/modelDecisions.txt
python rerun_trials.py wolverine_stream_delta stream_cheap_r9 79 $X --label dt_bedrock_new < /dev/null > $H/bedrock_new.log 2>&1 &
python rerun_trials.py wolverine_stream_delta stream_cheap_r9 79 $X --label dt_none --inputs $I/none < /dev/null > $H/none.log 2>&1
wait
python rerun_trials.py wolverine_stream_delta stream_cheap_r9 79 $X --label dt_aquiferTemp --inputs $I/aquiferTemp < /dev/null > $H/aquiferTemp.log 2>&1 &
python rerun_trials.py wolverine_stream_delta stream_cheap_r9 79 $X --label dt_airTempGW --inputs $I/airTempGW < /dev/null > $H/airTempGW.log 2>&1
wait
