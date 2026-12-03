#!/bin/bash
# Slate trials rerun on multi-calib 01ed6791 + layer-params + layer-transmissivity (summa_layerk 7e442eb2), label c01
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_layerk OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
X="--aligned --label c01 --targets discharge,stream_temperature,snotel_swe,modis_sca --extra scalarSoilBaseflow --extra scalarSurfaceRunoff \
  --extra mLayerTemp --extra mLayerVolFracLiq --extra mLayerVolFracIce --extra scalarStreamLatInflowTemp --extra scalarStreamTemp \
  --extra scalarStreamLatInflow --extra airtemp"
PY=~/miniconda3/envs/glacier/bin/python
$PY rerun_trials.py slate_stream_org_ir mc_org_ir 113 149 150 --jobs 3 $X &
$PY rerun_trials.py slate_stream_kfix_ir mc_kfix_ir 145 149 --jobs 2 $X &
$PY rerun_trials.py slate_stream_kfix mc_kfix 160 --jobs 1 $X &
wait
