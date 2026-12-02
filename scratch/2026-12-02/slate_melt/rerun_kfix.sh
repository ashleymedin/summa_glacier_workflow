#!/bin/bash
# mc_kfix's best-discharge and balanced trials rerun with every target scored
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_kfix mc_kfix "$@" --jobs 2 --aligned \
  --targets discharge,stream_temperature,snotel_swe,modis_sca --extra scalarSoilBaseflow --extra scalarSurfaceRunoff --extra mLayerTemp
