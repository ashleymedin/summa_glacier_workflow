#!/bin/bash
# Round 9's balanced general trials scored on round 10's code (summa_r10), calibration and held-out years, as calibrate.py scores them.
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r10 OMPI_MCA_mpi_yield_when_idle=1
L=logs/2026-11-26/gulkana_june; mkdir -p $L
A="--targets discharge,mass_balance,wgms_amce --aligned --extra scalarGlceMelt --ranks 2"
for s in "wolverine_general calibration_s43_1125r9 479" "gulkana_general calibration_s43_1125r9 474"; do
  set -- $s
  python rerun_trials.py $1 $2 $3 $A --label c10aligned < /dev/null > $L/$1_c10aligned.log 2>&1 &
  python rerun_trials.py $1 $2 $3 $A --calibration-years --label c10aligned_cal < /dev/null > $L/$1_c10aligned_cal.log 2>&1 &
done; wait; echo done
