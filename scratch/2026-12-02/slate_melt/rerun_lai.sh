#!/bin/bash
# mc_added_fc trial 121 with the forest (MODIS class 1) LAI set to 1 and 2 all year, against the table's 4
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
X="--extra scalarGroundAbsorbedSolar --extra scalarLWNetGround --extra scalarLAI --extra scalarCanopyIce --extra scalarCanopySublimation --extra scalarTotalET"
for L in 1.0 2.0; do
  ~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_short mc_added_fc ${T:-121} $X --aligned --targets discharge,stream_temperature,snotel_swe,modis_sca \
    --inputs ../scratch/2026-12-02/slate_melt/inputs_lai$L --label lai$L > ../scratch/2026-12-02/slate_melt/rerun_lai$L.log 2>&1 &
done
wait
