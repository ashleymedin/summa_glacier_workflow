#!/bin/bash
# Paper-1 r16 picks rerun on their glacier cases with summa main (the stream reruns' binary), to split binary from case in the stream-vs-glacier discharge gap.
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa
L=$(cd ../scratch/2026-12-15/r16_stream && pwd)
T=--targets=discharge,wgms_amce,mass_balance
python rerun_trials.py wolverine_added_10b calibration_r16 464 $T --aligned --label main --ranks 2 < /dev/null > $L/glacier_main_464.log 2>&1 &
python rerun_trials.py gulkana_added_10b calibration_r16_s43 434 $T --aligned --label main --ranks 2 < /dev/null > $L/glacier_main_434.log 2>&1 &
python rerun_trials.py wolverine_general calibration_r15_noflow 392 $T --aligned --label main --ranks 2 < /dev/null > $L/glacier_main_392.log 2>&1 &
python rerun_trials.py gulkana_general calibration_r16 461 $T --aligned --label main --ranks 2 < /dev/null > $L/glacier_main_461.log 2>&1 &
wait
echo "done $(date)" > $L/glacier_main.done
