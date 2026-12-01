#!/bin/bash
# trial 136 rerun with upland field capacity lowered, so thawed ground ice can drain sideways
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python
for fc in ${@:-0.10 0.06}; do
  caffeinate -ims $PY rerun_trials.py slate_stream_short mc_added_full 136 --pin fieldCapacity@upland=$fc --label fc$fc \
    --aligned --targets discharge,snotel_swe,modis_sca --extra scalarSoilBaseflow --extra scalarTotalET \
    --extra scalarTotalSoilLiq --extra scalarTotalSoilIce \
    --extra scalarSurfaceRunoff --extra scalarSoilDrainage --extra mLayerVolFracLiq --extra mLayerVolFracIce --extra mLayerTemp &
done
wait
