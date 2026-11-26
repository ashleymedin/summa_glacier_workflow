#!/bin/bash
# Trial 79 of stream_cheap_r9 on SUMMA gw-temp-hyd, groundwater at the deepest soil layer that carries water, with the reach heat terms written
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_gwtemp
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarLakeIceThick scalarStreamLatInflowTemp scalarStreamInflowTemp \
  scalarStreamFrictionHeat averageRoutedRunoffTemp scalarAquiferTemp scalarHypTemp scalarStreamSfcInflowTemp; do X="$X --extra $v"; done
python rerun_trials.py wolverine_stream_delta stream_cheap_r9 79 $X --drop wetlandWindFactor --drop wetlandAirCooling --label gwfix < /dev/null > ../scratch/2026-11-26/may_warm/gwfix.log 2>&1 || echo "gwfix failed" >> ../scratch/2026-11-26/may_warm/gwfix.log
