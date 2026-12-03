#!/bin/bash
# slate_stream_org_pfwd (org_pf on Bettles' wet days) searched as mc_org_ir was, and org_ir 113 rerun on it as a reference;
# first run on summa_layerk 5f7e1154 (worktree deleted 4 Dec), a restart runs on multi-calib
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python; L=../scratch/2026-12-03/slate_pfwd
caffeinate -ims -w $$ & disown
X="--aligned --targets discharge,stream_temperature,snotel_swe,modis_sca --extra scalarSoilBaseflow --extra scalarSurfaceRunoff \
  --extra mLayerTemp --extra mLayerVolFracLiq --extra mLayerVolFracIce --extra scalarStreamLatInflowTemp --extra scalarStreamTemp \
  --extra scalarStreamLatInflow --extra airtemp --extra scalarCanopyEvaporation --extra scalarCanopyTranspiration --extra scalarGroundEvaporation"
$PY rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $PWD/slate_stream_org_pfwd/summa_inputs \
  --forcing $PWD/slate_stream_org_pfwd/forcing --label pfwd2 > $L/rerun_113.log 2>&1 &
$PY calibrate.py calibrate slate_stream_org_pfwd --search domain --population 16 --generations 10 --ranks 4 --seed 42 \
  --cal-end 2011-12-31 --name mc_pfwd --targets discharge snotel_swe > $L/search.log 2>&1
wait
