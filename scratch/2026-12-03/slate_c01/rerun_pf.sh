#!/bin/bash
# org_ir trial 113 rerun on the permafrost-map starts (summa_layerk 7e442eb2): pf = the mat case's dry state with soil_permafrost.py
# (ESA CCI temperatures, ice-saturated below the mapped active layer), irT = org_ir's ice-rich state with the ESA CCI temperatures
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_layerk OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
X="--aligned --targets discharge,stream_temperature,snotel_swe,modis_sca --extra scalarSoilBaseflow --extra scalarSurfaceRunoff \
  --extra mLayerTemp --extra mLayerVolFracLiq --extra mLayerVolFracIce --extra scalarStreamLatInflowTemp --extra scalarStreamTemp \
  --extra scalarStreamLatInflow --extra airtemp"
PY=~/miniconda3/envs/glacier/bin/python
$PY rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $PWD/slate_stream_org_pf/summa_inputs --label pf &
$PY rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $PWD/../scratch/2026-12-03/slate_c01/inputs_irT --label irT &
wait
