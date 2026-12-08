#!/bin/bash
# Wolverine's aquifer stream search again (pinned at round 12's 457, aquifer freed) with two more targets that see the winter
# groundwater: temp_shoulder (water RMSE in April-May and October-November alone) and flow_low (discharge KGE on the lowest 30% of
# observed days, the driver's low_flow target, as the MODFLOW tests use); stream_r12aq's balanced trial left April +1.7 K and November +2.2 K; summa_r12.
cd "$(dirname "$0")/../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12
caffeinate -ims -w $$ & disown
L=../scratch/2026-12-08; step() { n=$1; shift; echo "$(date '+%m-%d %H:%M') $n"; "$@" < /dev/null > $L/aquifer_shoulder_$n.log 2>&1 && echo "$(date '+%m-%d %H:%M') $n done" || { echo "$(date '+%m-%d %H:%M') $n failed"; exit 1; }; }
T="discharge stream_temperature mass_balance temp_shoulder flow_low"
while pgrep -f "calibrate.py evaluate lemon_(stream_grus|grus_snow)" > /dev/null; do sleep 60; done
step search python calibrate.py calibrate wolverine_stream_delta --search stream --population 16 --generations 10 --ranks 3 \
  --pin-trial pin_r12:457 --free aquiferBaseflowRate aquiferBaseflowExp --name stream_r12sh --targets $T
step evaluate python calibrate.py evaluate wolverine_stream_delta --name stream_r12sh --ranks 2 --jobs 2 --targets $T
echo "$(date '+%m-%d %H:%M') all done"
