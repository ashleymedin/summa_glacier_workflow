#!/bin/bash
# mc_added_fc trial 121 with the spring (melting) snow albedo floor albedoMinSpring lowered from its 0.65 default
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
X="--extra scalarGroundAbsorbedSolar --extra scalarLWNetGround --extra scalarSenHeatGround --extra scalarLatHeatGround --extra scalarSnowAlbedo --extra airtemp"
for a in ${A:-0.5 0.4}; do
  ~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_short mc_added_fc ${T:-121} $X --aligned --targets discharge,stream_temperature,snotel_swe,modis_sca \
    --set albedoMinSpring=$a --label albmin$a > ../scratch/2026-12-02/slate_melt/rerun_albmin$a.log 2>&1 &
done
wait
