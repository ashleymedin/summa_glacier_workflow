#!/bin/bash
# slate_stream_canopy trial 61 of cheap_modis_sca (best KGE) on each canopy variant, multi-calib 24bb49b9
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python; L=../scratch/2026-12-01/canopy_split
caffeinate -ims -w $$ & disown
for v in noahmp_short clm_short beer_short noahmp_tall; do
  $PY rerun_trials.py slate_stream_canopy cheap_modis_sca 61 --inputs $L/inputs/$v --label $v --extra scalarSnowAlbedo --extra scalarGroundAbsorbedSolar > $L/$v.log 2>&1 &
done
wait
