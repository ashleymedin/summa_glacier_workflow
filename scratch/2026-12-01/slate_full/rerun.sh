#!/bin/bash
# mc_added_full's best-discharge (136) and balanced (147) trials rerun with every target scored
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python
$PY rerun_trials.py slate_stream_short mc_added_full ${@:-136 147} --jobs 2 --aligned \
  --targets discharge,stream_temperature,snotel_swe,modis_sca --extra scalarStreamTemp --extra airtemp
