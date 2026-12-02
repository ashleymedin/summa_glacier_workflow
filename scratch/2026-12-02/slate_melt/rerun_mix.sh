#!/bin/bash
# mc_added_fc trial 121 with soil thermal conductivity from its constituents (mixConstit, mineral thCond_soil) in place of funcSoilWet's quartz-like 7.7
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
X="--extra scalarSurfaceRunoff --extra scalarSoilBaseflow --extra mLayerTemp --extra mLayerVolFracIce --extra mLayerVolFracLiq"
for k in ${K:-1.5}; do
  ~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_short mc_added_fc ${T:-121} $X --aligned --targets discharge,stream_temperature,snotel_swe,modis_sca \
    --inputs ../scratch/2026-12-02/slate_melt/inputs_mix --set thCond_soil=$k --label mix$k > ../scratch/2026-12-02/slate_melt/rerun_mix$k.log 2>&1
done
