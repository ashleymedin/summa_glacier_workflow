#!/bin/bash
# org_ir trial 113 with the map shade on the permafrost-map start (as pfshd), with the reach's depth, flow and surface heat fluxes (pfbud);
# first run on summa_layerk 5f7e1154 (worktree deleted 4 Dec), a rerun runs on multi-calib
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
L=$PWD/../scratch/2026-12-03/stream_shade
X="--aligned --targets discharge,stream_temperature,snotel_swe,modis_sca"
for v in scalarStreamLatInflowTemp scalarStreamTemp scalarStreamLatInflow airtemp scalarStreamDepth scalarStreamVelocity scalarStreamWetFrac \
  scalarStreamOutflow scalarStreamInflow scalarStreamInflowTemp scalarStreamSfcInflow scalarStreamFrictionHeat scalarLakeIceThick scalarLakeLiqDepth \
  scalarGroundAbsorbedSolar scalarLWNetGround scalarSenHeatGround scalarLatHeatGround scalarGroundNetNrgFlux scalarSoilBaseflow scalarSurfaceRunoff; do X="$X --extra $v"; done
~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $L/inputs_pf --label pfbud
