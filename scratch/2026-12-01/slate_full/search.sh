#!/bin/bash
# Slate added-data setup calibrated on all six years (WY2006 to Dec 2011), discharge and SNOTEL SWE only, refInterceptCapRain searched
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python; L=../scratch/2026-12-01/slate_full
caffeinate -ims -w $$ & disown
$PY calibrate.py calibrate slate_stream_short --search domain --population 16 --generations 10 --ranks 4 --seed 42 \
  --cal-end 2011-12-31 --name mc_added_full --targets discharge snotel_swe > $L/search.log 2>&1
