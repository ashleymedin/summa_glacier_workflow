#!/bin/bash
# Reruns the stage-2 picks with the runoff split and the reach inflow temperatures written, to see which inflow sets the reach temperature early and late in the season.
cd "$(dirname "$0")/../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r14
X=""; for v in basin__ColumnOutflow basin__SoilDrainage basin__TotalRunoff averageRoutedRunoffTemp \
  scalarAquiferTemp scalarRootZoneTemp scalarStreamInflow scalarStreamInflowTemp scalarStreamLatInflow scalarStreamLatInflowTemp scalarStreamSfcInflow scalarStreamSfcInflowTemp \
  scalarStreamTemp scalarStreamOutflow scalarLakeDrainage scalarSnowDrainage scalarSurfaceRunoff scalarSoilBaseflow scalarAquiferBaseflow scalarRunoffMatHeat; do X="$X --extra $v"; done
for cs in slate_added_stream:1 wolverine_stream_delta:121 wolverine_general_stream:159 gulkana_stream:160 gulkana_general_stream:140 lemon_stream_grus:73; do
  c=${cs%:*} s=${cs#*:}
  python rerun_trials.py $c stage2_r15 $s $X --aligned --label inflow --ranks 2 < /dev/null > ../scratch/2026-12-14/inflow_$c.log 2>&1
  echo "$(date '+%a %H:%M') $c $s $?"
done
echo done
