#!/bin/bash
# Reruns the round-15 Slate trial that scores the autumn low flow best (329), to see its winter flow: slate_low.sh
cd "$(dirname "$0")/../../../runs"; L=$(cd ../scratch/2026-12-22/widths && pwd)
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r16t
python rerun_trials.py slate_added_stream calibration_r15 329 --label low --ranks 2 < /dev/null > $L/slate_low.log 2>&1; echo "slate 329 exit $?"
