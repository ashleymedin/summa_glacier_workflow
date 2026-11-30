#!/bin/bash
# the three Slate snow searches (GRACE, SNOTEL added data, MODIS general) on slate_stream_canopy, then the melt dates of each's best-KGE trial
cd "$(dirname "$0")/../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_perched OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python; L=../scratch/2026-11-30
for t in grace snotel_swe modis_sca; do
  $PY calibrate.py calibrate slate_stream_canopy --search domain --population 12 --generations 8 --ranks 4 --seed 42 \
    --name cheap_$t --targets discharge stream_temperature $t > $L/canopy_$t.log 2>&1
done
