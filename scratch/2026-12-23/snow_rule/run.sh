#!/bin/bash
# Low-multiplier Gulkana added-data trials of rounds 16 and 16t over the whole record, to see which leave no growing snow: run.sh
cd "$(dirname "$0")/../../../runs"; L=$(cd ../scratch/2026-12-23/snow_rule && pwd)
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1
( SUMMA_DIR=$HOME/Research/SummaSundials/summa_r16t python rerun_trials.py gulkana_stream onestage 709 1104 --label rule --ranks 2 < /dev/null > $L/16t.log 2>&1; echo "16t $?" ) &
( SUMMA_DIR=$HOME/Research/SummaSundials/summa_r14 python rerun_trials.py gulkana_added_10b calibration_r16_s43 203 261 --label rule --ranks 2 < /dev/null > $L/16.log 2>&1; echo "16 $?" ) &
wait
