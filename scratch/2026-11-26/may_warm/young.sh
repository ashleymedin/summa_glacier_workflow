#!/bin/bash
# Trial 79 on SUMMA young-recharge (dcead654): bedrock-layer soil drainage carries new water at its infiltration temperature into a mixed aquifer store
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_gwtemp
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarLakeIceThick scalarStreamLatInflowTemp scalarStreamInflowTemp \
  scalarStreamFrictionHeat averageRoutedRunoffTemp scalarAquiferTemp scalarHypTemp scalarStreamSfcInflowTemp scalarAquiferRecharge scalarRechargeNrgFlux scalarInfiltration scalarAquiferBaseflow; do X="$X --extra $v"; done
python rerun_trials.py wolverine_stream_delta stream_cheap_r9 79 $X --drop wetlandWindFactor --drop wetlandAirCooling --label young < /dev/null > ../scratch/2026-11-26/may_warm/young.log 2>&1 || echo "young failed" >> ../scratch/2026-11-26/may_warm/young.log
