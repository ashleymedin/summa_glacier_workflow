#!/bin/bash
# mc_added_fc trial 121 with qSurfScale pinned lower, so rain can fill a saturated area and run off (rain peaks too damped)
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
X="--extra scalarSurfaceRunoff --extra scalarSoilBaseflow"
for q in ${Q:-5 20}; do
  ~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_short mc_added_fc ${T:-121} $X --aligned --targets discharge,stream_temperature,snotel_swe,modis_sca \
    --pin qSurfScale=$q --label qs$q > ../scratch/2026-12-02/slate_melt/rerun_qs$q.log 2>&1
done
