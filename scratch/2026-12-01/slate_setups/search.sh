#!/bin/bash
# Slate's two setups on slate_stream_short, multi-calib 8b9070dc (summa_slate): added data scores SNOTEL SWE, general MODIS snow cover
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python; L=../scratch/2026-12-01/slate_setups
caffeinate -ims -w $$ & disown
for t in snotel_swe:added modis_sca:general; do
  $PY calibrate.py calibrate slate_stream_short --search domain --population 12 --generations 8 --ranks 3 --seed 42 \
    --name mc_${t#*:} --targets discharge stream_temperature ${t%:*} > $L/${t#*:}.log 2>&1 &
done
wait
