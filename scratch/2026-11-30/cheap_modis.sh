#!/bin/bash
# general Slate search: discharge, water temperature and MODIS basin snow-covered fraction, perched build
cd "$(dirname "$0")/../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_perched OMPI_MCA_mpi_yield_when_idle=1
~/miniconda3/envs/glacier/bin/python calibrate.py calibrate slate_stream_lat --search domain --population 12 --generations 8 --ranks 4 --seed 42 \
  --name cheap_modis --targets discharge stream_temperature modis_sca > ../scratch/2026-11-30/cheap_modis.log 2>&1
