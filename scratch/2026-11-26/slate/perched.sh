#!/bin/bash
# slate_stream_lat on the perched-frost build (multi-calib 1b9d7f5b, summa_perched): spin-up, then the cheap search (12 x 8, seed 42) and its evaluation
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_perched OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python; L=../scratch/2026-11-26/slate
$PY spinup.py slate_stream_lat > $L/spinup_perched.log 2>&1 &&
$PY calibrate.py calibrate slate_stream_lat --search domain --population 12 --generations 8 --ranks 4 --seed 42 --name cheap_perched > $L/cheap_perched.log 2>&1 &&
$PY calibrate.py evaluate slate_stream_lat --name cheap_perched --ranks 2 --jobs 2 > $L/cheap_perched_evaluate.log 2>&1
