#!/bin/bash
# Wolverine 420 as shd (map shade, multi-calib) with the reach ice, depth and snow on the cover
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1
export SUMMA_DIR=$HOME/Research/SummaSundials/summa
caffeinate -ims -w $$ & disown
L=$PWD/../scratch/2026-12-03/stream_shade
X="--aligned"; for x in scalarStreamTemp scalarStreamOutflow scalarStreamInflow scalarStreamLatInflow scalarStreamLatInflowTemp scalarLakeIceThick \
  scalarLakeLiqDepth scalarStreamDepth scalarStreamWetFrac scalarGroundAbsorbedSolar scalarGroundNetNrgFlux; do X="$X --extra $x"; done
python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --inputs $L/inputs_wolverine_stream_delta --label ice
