#!/bin/bash
# org_ir trial 113 as pfbud (map shade, permafrost-map start) with the reach depth from the routed discharge profile:
# rd2 at the case's n = 0.01, rd2n04 at n = 0.04
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_reachdepth OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
L=$PWD/../scratch/2026-12-03/stream_shade
H=$PWD/../scratch/2026-12-03/mizu_hydraulics
X="--aligned --targets discharge,stream_temperature,snotel_swe,modis_sca"
for v in scalarStreamLatInflowTemp scalarStreamTemp scalarStreamLatInflow airtemp scalarStreamDepth scalarStreamVelocity scalarStreamWetFrac \
  scalarStreamOutflow scalarStreamInflow scalarStreamInflowTemp scalarStreamSfcInflow scalarStreamFrictionHeat scalarLakeIceThick scalarLakeLiqDepth \
  scalarGroundAbsorbedSolar scalarLWNetGround scalarSenHeatGround scalarLatHeatGround scalarGroundNetNrgFlux scalarSoilBaseflow scalarSurfaceRunoff; do X="$X --extra $v"; done
P=~/miniconda3/envs/glacier/bin/python
$P rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $L/inputs_pf --label rd2 &
$P rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $L/inputs_pf --label rd2n04 --routing $H/mizuroute_n04.param &
wait
