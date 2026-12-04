#!/bin/bash
# Slate 113 as consr without the reach-ice change: layer-transmissivity 3722b5eb with multi-calib 897353c8 merged
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_reachice_base OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
L=$PWD/../scratch/2026-12-03/stream_shade
X="--aligned --targets discharge,stream_temperature,snotel_swe,modis_sca"
for v in scalarStreamTemp scalarStreamOutflow scalarStreamInflow scalarStreamLatInflow scalarStreamLatInflowTemp scalarStreamDepth scalarLakeIceThick \
  scalarLakeLiqDepth scalarGroundAbsorbedSolar scalarGroundNetNrgFlux scalarSnowAlbedo scalarSnowDepth \
  scalarSurfaceTemp mLayerTemp mLayerVolFracIce mLayerVolFracLiq mLayerDepth nSnow nLakeFrz nLake; do X="$X --extra $v"; done
~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $L/inputs_pf --label base
