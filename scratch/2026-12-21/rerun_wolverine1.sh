#!/bin/bash
# Reruns the balanced pick of Wolverine's one-stage 16t search (onestage_s43, sample 1048) over the whole record with the stream variables.
cd "$(dirname "$0")/../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r16t
L=$(cd ../scratch/2026-12-21 && pwd)
python rerun_trials.py wolverine_stream_delta onestage_s43 1048 --targets=discharge,stream_temperature,mass_balance --extra scalarStreamTemp --label r16t --ranks 2 < /dev/null > $L/wolverine1.log 2>&1
echo "done $(date)" > $L/wolverine1.done
