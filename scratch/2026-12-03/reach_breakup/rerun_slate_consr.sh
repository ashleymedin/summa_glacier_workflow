#!/bin/bash
# Slate 113 as brk on layer-transmissivity 3722b5eb with reach-ice merged (reach ice held apart from the routed flow), and the stream runoff
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_reachice_lk OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
L=$PWD/../scratch/2026-12-03/stream_shade
X="--aligned --targets discharge,stream_temperature,snotel_swe,modis_sca"
for v in scalarStreamTemp scalarStreamOutflow scalarStreamInflow scalarStreamLatInflow scalarStreamLatInflowTemp scalarStreamDepth scalarLakeIceThick \
  scalarLakeLiqDepth scalarGroundAbsorbedSolar scalarGroundNetNrgFlux scalarSnowAlbedo scalarSnowDepth \
  scalarSurfaceTemp scalarStreamRunoff mLayerTemp mLayerVolFracIce mLayerVolFracLiq mLayerDepth nSnow nLakeFrz nLake; do X="$X --extra $v"; done
~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $L/inputs_pf --label consr
