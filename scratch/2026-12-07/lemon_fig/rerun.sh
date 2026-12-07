#!/bin/bash
# Lemon's balanced trials (pick4.py, merged two-seed fronts over all four objectives), rerun plain, aligned and aligned_cal for
# plot_lemon_runs.py: added-data lemon_grus_snow calibration_pm_s43 342 (summa_r12), general lemon_general_grus calibration_r11_s43 333 (summa_r11).
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
A="--targets discharge,mass_balance,wgms_amce --aligned --extra scalarGlceMelt --ranks 2"; S=$HOME/Research/SummaSundials
one() { SUMMA_DIR=$S/$4 python rerun_trials.py $1 $2 $3 --ranks 2 && SUMMA_DIR=$S/$4 python rerun_trials.py $1 $2 $3 $A --label aligned &&
  SUMMA_DIR=$S/$4 python rerun_trials.py $1 $2 $3 $A --calibration-years --label aligned_cal && echo "done $1 $(date)" || echo "failed $1 $(date)"; }
one lemon_grus_snow calibration_pm_s43 342 summa_r12 > ../scratch/2026-12-07/lemon_fig/added.log 2>&1 &
one lemon_general_grus calibration_r11_s43 333 summa_r11 > ../scratch/2026-12-07/lemon_fig/general.log 2>&1 &
wait; echo "all done $(date)"
