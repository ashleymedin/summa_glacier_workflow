#!/bin/bash
# mc_added_fc's search (six years, discharge + SNOTEL SWE) on fixed snow conductivity, with it and the spring albedo floor searched
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python; L=../scratch/2026-12-02/slate_melt
caffeinate -ims -w $$ & disown
$PY calibrate.py calibrate slate_stream_kfix --search domain --population 16 --generations 10 --ranks 4 --seed 42 \
  --cal-end 2011-12-31 --name mc_kfix --targets discharge snotel_swe > $L/search.log 2>&1
