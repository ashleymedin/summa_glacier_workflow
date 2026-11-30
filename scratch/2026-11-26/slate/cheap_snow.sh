#!/bin/bash
# slate_stream_lat cheap search with GRACE and the canopy snow (unloading, interception capacity) on the perched build, then its evaluation
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_perched OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python; L=../scratch/2026-11-26/slate
$PY calibrate.py calibrate slate_stream_lat --search domain --population 12 --generations 8 --ranks 4 --seed 42 --name cheap_snow > $L/cheap_snow.log 2>&1 &&
$PY calibrate.py evaluate slate_stream_lat --name cheap_snow --ranks 2 --jobs 2 > $L/cheap_snow_evaluate.log 2>&1
