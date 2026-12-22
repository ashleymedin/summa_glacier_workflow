#!/bin/bash
# Added-data picks with one factor on rain and upland snowfall, from the water balance (water_factor.py), nothing else changed: factor_run.sh
cd "$(dirname "$0")/../../../runs"; export L=$(cd ../scratch/2026-12-23/forcing && pwd)
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_bank
caffeinate -ims -w $$ & disown
while pgrep -f "_height/config.toml" > /dev/null; do sleep 10; done
one() { python rerun_trials.py $1 $2 $3 --pin liquidPrecipMultip=$4 --pin frozenPrecipMultip@upland=$4 --label factor --ranks 2 < /dev/null > $L/$1_$3.log 2>&1; echo "$1 $3 x$4 exit $?"; }; export -f one
printf "%s\n" "wolverine_added_10b calibration_r16 464 1.6" "gulkana_added_10b calibration_r16_s43 434 1.45" "gulkana_added_10b calibration_r16_s43 261 1.4" "lemon_stream_grus onestage 819 1.56" "slate_added_stream onestage 1125 1.35" "wolverine_delta_trib onestage_s43_16t 1048 1.6" | xargs -P 5 -L 1 bash -c 'one $0 $1 $2 $3'
