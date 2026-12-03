#!/bin/bash
# Slate trials on the forcing given Bettles' wet-day share (wet_day_correction.py, monthly totals kept), summa_layerk 7e442eb2
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_layerk OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
F=$PWD/../data/domain_SlateCreek/forcing/SUMMA_input/wet_days_bettles
X="--aligned --forcing $F --targets discharge,stream_temperature,snotel_swe,modis_sca --extra scalarSoilBaseflow --extra scalarSurfaceRunoff \
  --extra mLayerTemp --extra mLayerVolFracLiq --extra mLayerVolFracIce --extra scalarStreamLatInflowTemp --extra scalarStreamTemp \
  --extra scalarStreamLatInflow --extra airtemp --extra scalarCanopyEvaporation --extra scalarCanopyTranspiration --extra scalarGroundEvaporation"
PY=~/miniconda3/envs/glacier/bin/python
$PY rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --label wd &
$PY rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $PWD/slate_stream_org_pf/summa_inputs --label pfwd &
$PY rerun_trials.py slate_stream_kfix mc_kfix 160 $X --label wd &
wait
