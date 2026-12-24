#!/bin/bash
# Salcha's general case spun up under the permafrost start rule, 30 cycles of WY2005: spin.sh
cd "$(dirname "$0")/../../../runs"; L=$PWD/../scratch/2026-12-25/breakup17
export PATH=$HOME/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa
caffeinate -ims -w $$ & disown
nice -n 10 python spinup.py salcha_general_valley > $L/spin.log 2>&1; echo "exit $?"; tail -2 $L/spin.log
