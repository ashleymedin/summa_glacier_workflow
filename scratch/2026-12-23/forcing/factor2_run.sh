#!/bin/bash
# Every setup's pick with its water-balance factor from the height2 runs (water_factor.py) on rain and upland snowfall, on summa's multi-calib, label factor2: factor2_run.sh
cd "$(dirname "$0")/../../../runs"; export L=$(cd ../scratch/2026-12-23/forcing && pwd)
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa
caffeinate -ims -w $$ & disown
one() { python rerun_trials.py $1 $2 $3 --pin liquidPrecipMultip=$4 --pin frozenPrecipMultip@upland=$4 --label factor2 --ranks 2 < /dev/null > $L/$1_$3_2.log 2>&1; echo "$1 $3 x$4 exit $?"; }; export -f one
printf "%s\n" "lemon_stream_grus onestage 819 1.56" "lemon_general_stream onestage 625 1.67" "wolverine_delta_trib onestage_s43_16t 1048 1.69" "wolverine_general_trib onestage_16t 1023 0.61" \
  "slate_added_stream onestage 1125 1.27" "slate_general_stream onestage 1137 1.42" "gulkana_general calibration_r16 461 2.39" "gulkana_added_10b calibration_r16_s43 261 1.5" "gulkana_added_10b calibration_r16_s43 434 1.5" \
  "wolverine_added_10b calibration_r16 464 1.69" "wolverine_general calibration_r15_noflow 392 0.61" | xargs -P 4 -L 1 bash -c 'one $0 $1 $2 $3'
