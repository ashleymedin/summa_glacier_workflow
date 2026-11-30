#!/bin/bash
# Trial 79 of stream_cheap_r9 on SUMMA under-ice (0de7f86a): the groundwater fix plus turbulent heat transfer from reach water to its ice cover
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_gwtemp
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarLakeIceThick scalarStreamLatInflowTemp scalarStreamInflowTemp \
  scalarStreamFrictionHeat averageRoutedRunoffTemp scalarAquiferTemp scalarHypTemp scalarStreamSfcInflowTemp scalarStreamDepth scalarStreamVelocity; do X="$X --extra $v"; done
python rerun_trials.py wolverine_stream_delta stream_cheap_r9 79 $X --drop wetlandWindFactor --drop wetlandAirCooling --label ice < /dev/null > ../scratch/2026-11-30/under_ice/ice.log 2>&1 || echo "ice failed" >> ../scratch/2026-11-30/under_ice/ice.log
