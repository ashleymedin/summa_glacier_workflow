#!/bin/bash
# on the conserving build (multi-calib 18b12fb5: aquiferTemp, bedStore): mc_org's search with fibric peat (k 1e-3) in the mat (slate_stream_org3), each layer draining at its own conductivity (SUMMA layer-transmissivity), field capacity widened to 0.3, ice impedance searched
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_layerk OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python; L=../scratch/2026-12-02/slate_organic
caffeinate -ims -w $$ & disown
$PY calibrate.py calibrate slate_stream_org3 --search domain --population 16 --generations 10 --ranks 4 --seed 42 \
  --cal-end 2011-12-31 --name mc_org3c --targets discharge snotel_swe > $L/search3c.log 2>&1
