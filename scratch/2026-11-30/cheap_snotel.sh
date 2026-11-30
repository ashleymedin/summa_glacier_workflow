#!/bin/bash
# added-data Slate search: discharge, water temperature and Coldfoot SNOTEL SWE (HRU 7), perched build
cd "$(dirname "$0")/../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_perched OMPI_MCA_mpi_yield_when_idle=1
~/miniconda3/envs/glacier/bin/python calibrate.py calibrate slate_stream_lat --search domain --population 12 --generations 8 --ranks 4 --seed 42 \
  --name cheap_snotel --targets discharge stream_temperature snotel_swe > ../scratch/2026-11-30/cheap_snotel.log 2>&1
