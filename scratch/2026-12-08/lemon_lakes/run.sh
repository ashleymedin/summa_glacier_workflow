#!/bin/bash
# Lemon's stream case with the Thomas lakes at their imagery areas (cases.yaml): rebuilt, spun up, trial 342 rerun for the figures,
# then the aquifer stream search pinned at 342 (as aquifer/run.sh's Wolverine one), once the Wolverine search frees its cores; summa_r12.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12
caffeinate -ims -w $$ & disown
L=$PWD/scratch/2026-12-08/lemon_lakes; step() { n=$1; shift; echo "$(date '+%m-%d %H:%M') $n"; "$@" < /dev/null > $L/$n.log 2>&1 && echo "$(date '+%m-%d %H:%M') $n done" || { echo "$(date '+%m-%d %H:%M') $n failed"; exit 1; }; }
while pgrep -f "general_path/run.sh" > /dev/null; do sleep 60; done
step build python build_cases.py cases.yaml lemon_stream_grus
cd runs
ln -sfn ../lemon_grus_snow/calibration_pm_s43 lemon_stream_grus/calibration_pm_s43
step spin python spinup.py lemon_stream_grus
X="--extra scalarStreamTemp --extra scalarStreamOutflow --extra scalarStreamLatInflow --extra scalarLakeIceThick --extra scalarWetlandFullArea"
step rerun python rerun_trials.py lemon_stream_grus calibration_pm_s43 342 $X --ranks 2 --label lakes2
while pgrep -f "calibrate.py calibrate wolverine_stream_delta" > /dev/null; do sleep 60; done
step search python calibrate.py calibrate lemon_stream_grus --search stream --population 16 --generations 10 --ranks 4 \
  --free aquiferBaseflowRate aquiferBaseflowExp --pin-trial calibration_pm_s43:342 --name stream_r12aq
step evaluate python calibrate.py evaluate lemon_stream_grus --name stream_r12aq --ranks 2 --jobs 2
echo "$(date '+%m-%d %H:%M') all done"
