#!/bin/bash
# Slate 113 as cons without the reach-ice change: the same layer-transmissivity commit (2b4903c5)
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_reachice_base OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
L=$PWD/../scratch/2026-12-03/stream_shade
X="--aligned --targets discharge,stream_temperature,snotel_swe,modis_sca"
for v in scalarStreamTemp scalarStreamOutflow scalarStreamInflow scalarStreamLatInflow scalarStreamLatInflowTemp scalarStreamDepth scalarLakeIceThick \
  scalarLakeLiqDepth scalarGroundAbsorbedSolar scalarGroundNetNrgFlux scalarSnowAlbedo scalarSnowDepth \
  scalarSurfaceTemp mLayerTemp mLayerVolFracIce mLayerVolFracLiq mLayerDepth nSnow nLakeFrz nLake; do X="$X --extra $v"; done
~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $L/inputs_pf --label base
