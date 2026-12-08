#!/bin/bash
# Wolverine's second-stage stream search (pinned at round 12's 457, stream and aquifer parameters free) on water temperature and
# flow_low alone (discharge KGE on the lowest 30% of observed days, the driver's low_flow target as in the MODFLOW tests);
# stream_r12aq's balanced trial left April +1.7 K and November +2.2 K; summa_r12.
cd "$(dirname "$0")/../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12
caffeinate -ims -w $$ & disown
L=../scratch/2026-12-08; step() { n=$1; shift; echo "$(date '+%m-%d %H:%M') $n"; "$@" < /dev/null > $L/aquifer_shoulder_$n.log 2>&1 && echo "$(date '+%m-%d %H:%M') $n done" || { echo "$(date '+%m-%d %H:%M') $n failed"; exit 1; }; }
T="stream_temperature flow_low"
while pgrep -f "calibrate.py evaluate lemon_(stream_grus|grus_snow)" > /dev/null; do sleep 60; done
step search python calibrate.py calibrate wolverine_stream_delta --search stream --population 16 --generations 10 --ranks 3 \
  --pin-trial pin_r12:457 --free aquiferBaseflowRate aquiferBaseflowExp --name stream_r12lf --targets $T
step evaluate python calibrate.py evaluate wolverine_stream_delta --name stream_r12lf --ranks 2 --jobs 2 --targets $T
echo "$(date '+%m-%d %H:%M') all done"
