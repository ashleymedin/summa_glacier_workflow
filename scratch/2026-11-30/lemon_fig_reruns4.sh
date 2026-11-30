#!/bin/bash
# The figures' trials picked as balanced over all four objectives (discharge, stakes or WGMS, Hugonnet G1 and G2; merged fronts, each scaled
# by its span): lemon_grus_snow calibration 458 and lemon_general_grus cheap_adv 6, each rerun plain and aligned; 2 ranks, one at a time.
cd "$(dirname "$0")/../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1
A="--targets discharge,mass_balance,wgms_amce --aligned --extra scalarGlceMelt --ranks 2"; S=$HOME/Research/SummaSundials
for x in "lemon_grus_snow calibration 458 summa_r10" "lemon_general_grus cheap_adv 6 summa_adv"; do set -- $x
  export SUMMA_DIR=$S/$4
  python rerun_trials.py $1 $2 $3 --ranks 2 && python rerun_trials.py $1 $2 $3 $A --label aligned &&
  python rerun_trials.py $1 $2 $3 $A --calibration-years --label aligned_cal || { echo "failed $1 $(date)"; exit 1; }
done; echo "done $(date)"
