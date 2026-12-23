#!/bin/bash
# The picks not yet rerun since a start file keeps the upland's own height, on summa's multi-calib, label height2: rest.sh
cd "$(dirname "$0")/../../../runs"; export L=$(cd ../scratch/2026-12-23/land_height && pwd)
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa
caffeinate -ims -w $$ & disown
one() { python rerun_trials.py $1 $2 $3 --label height2 --ranks 2 < /dev/null > $L/$1_$3_2.log 2>&1; echo "$1 $3 exit $?"; }; export -f one
printf "%s\n" "wolverine_general calibration_r15_noflow 392" "gulkana_added_10b calibration_r16_s43 261" "gulkana_added_10b calibration_r16_s43 434" \
  "lemon_stream_grus onestage 819" "lemon_general_stream onestage 625" "slate_added_stream onestage 1125" "slate_general_stream onestage 1137" | xargs -P 4 -L 1 bash -c 'one $0 $1 $2'
