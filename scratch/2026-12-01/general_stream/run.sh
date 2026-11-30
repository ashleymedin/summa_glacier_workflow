#!/bin/bash
# wolverine_general_stream on general trial 454: the reach grows with the glacier's retreat, the lake is the Millan bed's basin below its sill.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_reach OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/runs/logs/2026-12-01/general_stream; mkdir -p $L; cd runs
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || echo "$n failed"; }
[ -e wolverine_general_stream/calibration_s43 ] || ln -s ../wolverine_general/calibration_s43 wolverine_general_stream/calibration_s43
step spinup python spinup.py wolverine_general_stream
X="--extra scalarStreamTemp --extra scalarStreamOutflow --extra scalarStreamLatInflow --extra scalarWetlandFullArea --extra scalarWetlandSediment"
step bed python rerun_trials.py wolverine_general_stream calibration_s43 454 $X --aligned --label bed
step nosed python rerun_trials.py wolverine_general_stream calibration_s43 454 $X --aligned --set wetlandSedConc=0 --label nosed
echo "$(date +%H:%M) done"
