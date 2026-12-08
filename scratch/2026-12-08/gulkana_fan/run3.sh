#!/bin/bash
# Gulkana second-stage stream search (water temperature and flow_low) on the imagery fan (run.sh after its reruns), waiting only on the Lemon stream and added-data evaluations, on summa_r12.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12
caffeinate -ims -w $$ & disown
L=$PWD/scratch/2026-12-08/gulkana_fan; step() { n=$1; shift; echo "$(date '+%m-%d %H:%M') $n"; "$@" < /dev/null > $L/$n.log 2>&1 && echo "$(date '+%m-%d %H:%M') $n done" || { echo "$(date '+%m-%d %H:%M') $n failed"; exit 1; }; }
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamWetFrac scalarWetlandFullArea scalarLakeIceThick scalarLakeWhiteIceThick scalarSnowDepth; do X="$X --extra $v"; done
cd runs
T="stream_temperature flow_low"
while pgrep -f "calibrate.py evaluate lemon_(stream_grus|grus_snow)" > /dev/null; do sleep 60; done
step search python calibrate.py calibrate gulkana_stream --search stream --population 16 --generations 10 --ranks 4 \
  --pin-trial pin_r12:444 --free aquiferBaseflowRate aquiferBaseflowExp --name stream_r12lf --targets $T
step evaluate python calibrate.py evaluate gulkana_stream --name stream_r12lf --ranks 2 --jobs 2 --targets $T
echo "$(date '+%m-%d %H:%M') all done"
