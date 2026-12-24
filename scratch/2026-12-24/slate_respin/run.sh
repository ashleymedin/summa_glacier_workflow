#!/bin/bash
# Slate's general stream cases spun up on the entry -113 build: run.sh
cd "$(dirname "$0")/../../../runs"; L=$PWD/../scratch/2026-12-24/slate_respin; export PATH=$HOME/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 OPENBLAS_NUM_THREADS=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa
caffeinate -ims -w $$ & disown
for c in slate_general_stream slate_general_stream_valley; do (python spinup.py $c > $L/$c.log 2>&1; echo "$c exit $?") & p+=($!); done; wait "${p[@]}"
