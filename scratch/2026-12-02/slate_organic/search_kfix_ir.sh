#!/bin/bash
# on the conserving build (multi-calib 18b12fb5: aquiferTemp, bedStore): slate_stream_kfix_ir, the upland soil starting ice-rich (0.9 of porosity), each layer draining at its own conductivity (SUMMA layer-transmissivity)
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_layerk OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python; L=../scratch/2026-12-02/slate_organic
caffeinate -ims -w $$ & disown
$PY calibrate.py calibrate slate_stream_kfix_ir --search domain --population 16 --generations 10 --ranks 4 --seed 42 \
  --cal-end 2011-12-31 --name mc_kfix_ir --targets discharge snotel_swe > $L/search_kfix_ir.log 2>&1
