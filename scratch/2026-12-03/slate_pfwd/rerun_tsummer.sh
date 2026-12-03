#!/bin/bash
# org_ir 113 on slate_stream_org_pfwd's inputs with SNOTEL 958's temperature offsets in June-September only (summer_temp.py)
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_layerk OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
X="--aligned --targets discharge,stream_temperature,snotel_swe,modis_sca --extra scalarSoilBaseflow --extra scalarSurfaceRunoff \
  --extra mLayerTemp --extra mLayerVolFracLiq --extra mLayerVolFracIce --extra scalarStreamLatInflowTemp --extra scalarStreamTemp \
  --extra scalarStreamLatInflow --extra airtemp"
~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $PWD/slate_stream_org_pfwd/summa_inputs \
  --forcing $PWD/../data/domain_SlateCreek/forcing/SUMMA_input/wet_days_tsummer --label pfwdts
