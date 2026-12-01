#!/bin/bash
# mc_added_fc's best-discharge (121) and balanced (154) trials rerun with every target scored and the soil budget
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python
$PY rerun_trials.py slate_stream_short mc_added_fc ${@:-121 154} --jobs 2 --aligned \
  --targets discharge,stream_temperature,snotel_swe,modis_sca --extra scalarStreamTemp --extra airtemp --extra scalarSoilBaseflow --extra scalarTotalET --extra scalarTotalSoilLiq --extra scalarTotalSoilIce --extra scalarSurfaceRunoff --extra scalarSoilDrainage --extra mLayerVolFracLiq --extra mLayerVolFracIce --extra mLayerTemp
