#!/bin/bash
# Trial 79 on SUMMA gw-temp-hyd with the soil and bedrock layer temperatures written (daily snapshots), to choose where the aquifer water circulates
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_gwtemp
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarLakeIceThick scalarStreamLatInflowTemp scalarStreamInflowTemp \
  scalarStreamFrictionHeat averageRoutedRunoffTemp scalarAquiferTemp scalarHypTemp scalarStreamSfcInflowTemp mLayerTemp mLayerHeight mLayerVolFracLiq nSnow nLake nSoil scalarAquiferRecharge; do X="$X --extra $v"; done
python rerun_trials.py wolverine_stream_delta stream_cheap_r9 79 $X --drop wetlandWindFactor --drop wetlandAirCooling --label layers < /dev/null > ../scratch/2026-11-26/may_warm/layers.log 2>&1 || echo "layers failed" >> ../scratch/2026-11-26/may_warm/layers.log
