#!/bin/bash
# cheap_snow trials 95 (best discharge) and 79 (best GRACE) rerun with snow, canopy and soil-layer outputs, for the SNOTEL comparison
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_perched OMPI_MCA_mpi_yield_when_idle=1
X="--extra scalarCanopySublimation --extra scalarGroundSublimation --extra scalarCanopySnowUnloading --extra scalarThroughfallSnow --extra scalarCanopyIce --extra mLayerTemp --extra mLayerHeight --extra mLayerDepth --extra mLayerVolFracIce --extra mLayerVolFracLiq --ranks 2"
for s in 95 79; do
  ~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_lat cheap_snow $s $X --label snow > ../scratch/2026-11-26/slate/rerun_snow_$s.log 2>&1 &
done
wait
