#!/bin/bash
# What precipElevGrad does within the bands: added-data picks on the entry -113 build with it as is (label now) and at 0 (label grad0): run.sh
cd "$(dirname "$0")/../../../runs"; export L=$(cd ../scratch/2026-12-24/precip_grad && pwd)
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa
caffeinate -ims -w $$ & disown
one() { l=$4; shift 0; e=(); [ $l = grad0 ] && e=(--set precipElevGrad=0); python rerun_trials.py $1 $2 $3 "${e[@]}" --label $l --ranks 2 < /dev/null > $L/$1_$3_$l.log 2>&1; echo "$1 $3 $l exit $?"; }; export -f one
printf "%s\n" "wolverine_added_10b calibration_r16 464 now" "wolverine_added_10b calibration_r16 464 grad0" "gulkana_added_10b calibration_r16_s43 261 now" "gulkana_added_10b calibration_r16_s43 261 grad0" | xargs -P 3 -L 1 bash -c 'one $0 $1 $2 $3'
