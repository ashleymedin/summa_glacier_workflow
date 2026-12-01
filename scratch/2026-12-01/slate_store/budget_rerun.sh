#!/bin/bash
# trial 136 rerun with the soil water budget and profile written daily
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python
ex=""; for v in scalarSoilBaseflow scalarTotalET scalarCanopyTranspiration scalarCanopyEvaporation scalarGroundEvaporation \
  scalarSoilDrainage scalarInfiltration scalarSurfaceRunoff mLayerBaseflow mLayerVolFracIce mLayerVolFracLiq mLayerTemp \
  scalarTotalSoilLiq scalarTotalSoilIce airtemp; do ex="$ex --extra $v"; done
caffeinate -ims $PY rerun_trials.py slate_stream_short mc_added_full ${@:-136} --label budget --aligned --targets discharge $ex
