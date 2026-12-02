#!/bin/bash
# mc_added_fc trial 121 with a fixed snow thermal conductivity (smnv2000) of taiga-snow size, against Jordan (1991)
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
X="--extra scalarGroundAbsorbedSolar --extra scalarLWNetGround --extra scalarSenHeatGround --extra scalarLatHeatGround --extra scalarGroundNetNrgFlux --extra scalarSnowAlbedo --extra airtemp --extra mLayerTemp --extra nSnow --extra scalarSnowDepth"
for k in ${K:-0.1 0.15}; do
  ~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_short mc_added_fc ${T:-121} $X --aligned --targets discharge,stream_temperature,snotel_swe,modis_sca \
    --inputs ../scratch/2026-12-02/slate_melt/inputs_smnv --set fixedThermalCond_snow=$k ${EXTRA} --label k$k${LAB} > ../scratch/2026-12-02/slate_melt/rerun_k$k${LAB}.log 2>&1 &
done
wait
