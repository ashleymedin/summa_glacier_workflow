#!/bin/bash
# trial 113 as pfbud, plus the soil column and the surface runoff split, for choosing what surface runoff meets (label given as $1, SUMMA_DIR from env)
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=${SUMMA_DIR:-~/Research/SummaSundials/summa_layerk} OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
L=$PWD/../scratch/2026-12-03/stream_shade
X="--aligned --targets discharge,stream_temperature,snotel_swe,modis_sca"
for v in scalarStreamLatInflowTemp scalarStreamTemp scalarStreamLatInflow airtemp scalarStreamOutflow scalarSurfaceRunoff scalarSoilBaseflow \
  scalarSurfaceRunoff_IE scalarSurfaceRunoff_SE scalarInfiltration scalarRainPlusMelt scalarTwetbulb scalarThroughfallRain \
  mLayerTemp mLayerVolFracLiq mLayerVolFracIce mLayerDepth scalarSnowDepth ${EXTRA:-}; do X="$X --extra $v"; done
~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $L/inputs_pf --label ${1:-pfmat0}
