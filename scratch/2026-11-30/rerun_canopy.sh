#!/bin/bash
# cheap_snow trial 95 on two canopy changes: (A) two-stream canopy radiation, (B) mixed tundra 0.5 m tall (buried by snow)
cd "$(dirname "$0")/../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_perched OMPI_MCA_mpi_yield_when_idle=1
X="--extra scalarGroundAbsorbedSolar --extra scalarCanopyAbsorbedSolar --extra mLayerTemp --extra mLayerHeight --extra mLayerDepth --extra mLayerVolFracIce --extra mLayerVolFracLiq --extra scalarCanopySublimation --extra scalarCanopySnowUnloading --ranks 2"
for v in noahrad tundra; do
  ~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_lat cheap_snow 95 $X --inputs ../scratch/2026-11-30/inputs_$v --label $v > ../scratch/2026-11-30/rerun_$v.log 2>&1 &
done
wait
