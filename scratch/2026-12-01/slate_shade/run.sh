#!/bin/bash
# slate added-data trial 35 on SUMMA stream-shade: shade 0 (against summa_slate's sample_35_water), then 0.3, 0.5, 0.7
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_shade OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python; L=../scratch/2026-12-01/slate_shade
E="--extra scalarStreamLatInflowTemp --extra scalarStreamLatInflow --extra scalarStreamTemp --extra airtemp"
for s in ${@:-0 0.3 0.5 0.7}; do
  $PY rerun_trials.py slate_stream_short mc_added 35 --inputs $L/inputs --label shade$s --set streamShadeFrac=$s $E > $L/shade$s.log 2>&1 &
done
wait
