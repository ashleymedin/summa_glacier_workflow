#!/bin/bash
# Trial 420's delta case on SUMMA under-ice (68728d52) under gwTemp aquiferTemp and airTemp; soilBase is sample_420_underice
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_gwtemp OMPI_MCA_mpi_yield_when_idle=1
S=$PWD/scratch/2026-12-01/under_ice; L=$PWD/runs/logs/2026-12-01/under_ice; mkdir -p $L; cd runs
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarLakeIceThick scalarStreamLatInflowTemp scalarStreamDepth scalarStreamVelocity; do X="$X --extra $v"; done
for opt in aquiferTemp airTemp; do
  D=$S/inputs_$opt; rm -rf $D; cp -R wolverine_stream_delta/summa_inputs $D
  sed -i '' "/^deepTherml /a\\
gwTemp                          $opt     ! temperature of the groundwater reaching the channel
" $D/modelDecisions.txt
  python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --inputs $D --label underice_$opt < /dev/null > $L/underice_$opt.log 2>&1 || echo "$opt failed" &
done
wait; echo "$(date +%H:%M) done"
