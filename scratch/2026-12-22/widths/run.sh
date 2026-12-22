#!/bin/bash
# Reruns the 16t picks of the Wolverine and Lemon stream cases at their measured widths, with the reach's own Manning n read (summa_mann): run.sh
cd "$(dirname "$0")/../../../runs"; L=$(cd ../scratch/2026-12-22/widths && pwd)
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_mann
caffeinate -ims -w $$ & disown
one() { python rerun_trials.py $1 $2 $3 --label width --ranks 2 < /dev/null > $L/$1.log 2>&1; echo "$1 exit $?"; }
one wolverine_stream_delta onestage_s43 1048 & one wolverine_general_stream onestage 1023 & one lemon_stream_grus onestage 819 & one lemon_general_stream onestage 625 & wait
