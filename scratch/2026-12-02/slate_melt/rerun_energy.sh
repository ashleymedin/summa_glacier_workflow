#!/bin/bash
# mc_added_fc trial 121 rerun with the snow and canopy energy terms, to see why the forest HRUs melt out late
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
X=""
for v in scalarLAI scalarSAI scalarSnowAlbedo scalarGroundAbsorbedSolar scalarCanopyAbsorbedSolar scalarLWNetGround scalarSenHeatGround \
         scalarLatHeatGround scalarGroundNetNrgFlux scalarCanopyIce scalarCanopySublimation scalarCanopySnowUnloading \
         SWRadAtm LWRadAtm airtemp scalarSurfaceTemp scalarCanopyTemp scalarSnowDepth scalarGroundSnowFraction; do X="$X --extra $v"; done
~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_short mc_added_fc 121 $X --label energy ${@}
