#!/bin/bash
# Current picks on SUMMA branch slope-sun and the start files of patch_inputs.py, nothing refitted, label slope; compare with height2: run.sh
cd "$(dirname "$0")/../../../runs"; export L=$(cd ../scratch/2026-12-23/aspect && pwd)
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_slope
caffeinate -ims -w $$ & disown
for i in $(seq 90); do pgrep -f "_height2/config.toml" > /dev/null || break; sleep 10; done
one() { s=$SECONDS; python rerun_trials.py $1 $2 $3 --inputs $L/inputs/$1 --label slope --ranks 2 < /dev/null > $L/$1_$3.log 2>&1; echo "$1 $3 exit $? $((SECONDS-s)) s"; }; export -f one
printf "%s\n" "lemon_stream_grus onestage 819" "lemon_general_stream onestage 625" "wolverine_added_10b calibration_r16 464" "wolverine_general calibration_r15_noflow 392" \
  "gulkana_added_10b calibration_r16_s43 434" "gulkana_added_10b calibration_r16_s43 261" "gulkana_general calibration_r16 461" | xargs -P 4 -L 1 bash -c 'one $0 $1 $2'
