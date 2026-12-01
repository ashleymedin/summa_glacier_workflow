#!/bin/bash
# Gulkana trial 440's fan on SUMMA under-ice (68728d52) under gwTemp soilBase and airTemp, bedrockLyrs as in Fig 3
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_gwtemp OMPI_MCA_mpi_yield_when_idle=1
S=$PWD/scratch/2026-12-01/under_ice; L=$PWD/runs/logs/2026-12-01/under_ice; mkdir -p $L; cd runs
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarLakeIceThick scalarStreamLatInflowTemp scalarStreamDepth scalarStreamVelocity; do X="$X --extra $v"; done
python rerun_trials.py gulkana_stream calibration_final 440 $X --inputs gulkana_stream_fan/summa_inputs --label fan_underice < /dev/null > $L/g_fan_underice.log 2>&1 || echo "soilBase failed" &
D=$S/inputs_gulkana_airTemp; rm -rf $D; cp -R gulkana_stream_fan/summa_inputs $D
sed -i '' "/^deepTherml /a\\
gwTemp                          airTemp     ! temperature of the groundwater reaching the channel
" $D/modelDecisions.txt
python rerun_trials.py gulkana_stream calibration_final 440 $X --inputs $D --label fan_underice_airTemp < /dev/null > $L/g_fan_underice_airTemp.log 2>&1 || echo "airTemp failed" &
wait; echo "$(date +%H:%M) done"
