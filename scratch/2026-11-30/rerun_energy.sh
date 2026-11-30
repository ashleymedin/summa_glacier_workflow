#!/bin/bash
# cheap_snow trial 95 (snow x1.39) rerun with the ground and snow energy terms, to see why melt-out is late
cd "$(dirname "$0")/../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_perched OMPI_MCA_mpi_yield_when_idle=1
X=""
for v in scalarSnowAlbedo scalarGroundAbsorbedSolar scalarLWNetGround scalarSenHeatGround scalarLatHeatGround scalarGroundNetNrgFlux \
         scalarCanopyAbsorbedSolar scalarSurfaceTemp scalarCanopyTemp \
         mLayerTemp mLayerHeight mLayerDepth mLayerVolFracIce mLayerVolFracLiq; do X="$X --extra $v"; done
~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_lat cheap_snow 95 $X --ranks 2 --label energy > ../scratch/2026-11-30/rerun_energy.log 2>&1
