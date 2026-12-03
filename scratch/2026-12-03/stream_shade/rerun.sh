#!/bin/bash
# org_ir trial 113 with the map shade (stream_shade.json) on summa_layerk 5f7e1154: on org_ir's start (shd), on the permafrost-map
# start (pfshd), and at shade 0 (sh0) to check the merge against c01
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_layerk OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
L=$PWD/../scratch/2026-12-03/stream_shade
X="--aligned --targets discharge,stream_temperature,snotel_swe,modis_sca --extra scalarSoilBaseflow --extra scalarSurfaceRunoff \
  --extra mLayerTemp --extra mLayerVolFracLiq --extra mLayerVolFracIce --extra scalarStreamLatInflowTemp --extra scalarStreamTemp \
  --extra scalarStreamLatInflow --extra airtemp"
PY=~/miniconda3/envs/glacier/bin/python
$PY rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $L/inputs_ir --label shd &
$PY rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $L/inputs_pf --label pfshd &
$PY rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --label sh0 &
wait
