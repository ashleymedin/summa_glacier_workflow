#!/bin/bash
# Slate 113 as pfbud (map shade, permafrost-map start) on <summa dir> $1 with label $2: multi-calib against reach-overflow
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=$1 OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
L=$PWD/../scratch/2026-12-03/stream_shade
X="--aligned --targets discharge,stream_temperature,snotel_swe,modis_sca"
for v in scalarStreamTemp scalarStreamOutflow scalarStreamInflow scalarStreamLatInflow scalarStreamLatInflowTemp scalarStreamDepth scalarLakeIceThick \
  scalarLakeLiqDepth scalarGroundAbsorbedSolar scalarGroundNetNrgFlux scalarStreamRunoff scalarStreamBedIce scalarStreamBedIceHeat; do X="$X --extra $v"; done
[ "$2" = mc ] && X=${X/--extra scalarStreamBedIce --extra scalarStreamBedIceHeat/}
~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $L/inputs_pf --label $2
