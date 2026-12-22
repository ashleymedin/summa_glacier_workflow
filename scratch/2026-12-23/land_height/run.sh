#!/bin/bash
# Picks and threshold trials on the upland-height build (the upland keeps its own height as the ice thins), whole record, label height: run.sh
cd "$(dirname "$0")/../../../runs"; export L=$(cd ../scratch/2026-12-23/land_height && pwd)
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_bank
caffeinate -ims -w $$ & disown
one() { python rerun_trials.py $1 $2 $3 --label height --ranks 2 < /dev/null > $L/$1_$3.log 2>&1; echo "$1 $3 exit $?"; }; export -f one
printf "%s\n" "wolverine_added_10b calibration_r16 464" "wolverine_general calibration_r15_noflow 392" "gulkana_added_10b calibration_r16_s43 434" "gulkana_general calibration_r16 461" "gulkana_added_10b calibration_r16_s43 203" "gulkana_added_10b calibration_r16_s43 261" \
  "wolverine_general_trib onestage_16t 1023" "wolverine_delta_trib onestage_s43_16t 1048" "gulkana_stream onestage 1104" "lemon_stream_grus onestage 819" | xargs -P 5 -L 1 bash -c 'one $0 $1 $2'
