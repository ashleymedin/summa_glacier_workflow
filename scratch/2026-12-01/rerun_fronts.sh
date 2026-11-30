#!/bin/bash
# best-KGE and best-snow-target trials of the three slate_stream_canopy searches, daily output for melt dates
cd "$(dirname "$0")/../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_perched OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python; L=../scratch/2026-12-01
$PY rerun_trials.py slate_stream_canopy cheap_modis_sca 61 95 --ranks 2 --jobs 1 > $L/rerun_modis.log 2>&1 &
$PY rerun_trials.py slate_stream_canopy cheap_snotel_swe 21 60 --ranks 2 --jobs 1 > $L/rerun_snotel.log 2>&1 &
wait
$PY rerun_trials.py slate_stream_canopy cheap_grace 83 70 --ranks 2 --jobs 2 > $L/rerun_grace.log 2>&1
