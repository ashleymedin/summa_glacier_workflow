#!/bin/bash
# mc_added_fc trial 121 with every melt lever at once: snow conductivity 0.1 (smnv2000), albedoMinSpring 0.5, SNOTEL air offset, forest LAI 2
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
S=../scratch/2026-12-02/slate_melt
X="--extra scalarGroundAbsorbedSolar --extra scalarLWNetGround --extra scalarSenHeatGround --extra scalarLatHeatGround --extra scalarGroundNetNrgFlux --extra scalarSnowAlbedo --extra airtemp --extra mLayerTemp"
~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_short mc_added_fc ${T:-121} $X --aligned --targets discharge,stream_temperature,snotel_swe,modis_sca \
  --inputs $S/inputs_combo --forcing $S/forcing_tcorr --set fixedThermalCond_snow=0.1 --set albedoMinSpring=0.5 --label combo > $S/rerun_combo.log 2>&1
