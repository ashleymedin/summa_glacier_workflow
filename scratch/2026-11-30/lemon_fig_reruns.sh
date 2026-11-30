#!/bin/bash
# The figure's reruns now, beside lemon_post.py's front evaluation: lemon_grus_snow's balanced trial 480 aligned (all years and calibration years),
# then lemon_general_grus cheap_adv's balanced trial 75 plain and aligned; 2 ranks, one at a time. lemon_post.py's own aligned reruns of 480 repeat these later.
cd "$(dirname "$0")/../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1
A="--targets discharge,mass_balance,wgms_amce --aligned --extra scalarGlceMelt --ranks 2"
S=$HOME/Research/SummaSundials
SUMMA_DIR=$S/summa_r10 python rerun_trials.py lemon_grus_snow calibration 480 $A --label aligned &&
SUMMA_DIR=$S/summa_r10 python rerun_trials.py lemon_grus_snow calibration 480 $A --calibration-years --label aligned_cal &&
SUMMA_DIR=$S/summa_adv python rerun_trials.py lemon_general_grus cheap_adv 75 --ranks 2 &&
SUMMA_DIR=$S/summa_adv python rerun_trials.py lemon_general_grus cheap_adv 75 $A --label aligned &&
SUMMA_DIR=$S/summa_adv python rerun_trials.py lemon_general_grus cheap_adv 75 $A --calibration-years --label aligned_cal && echo "done $(date)" || echo "failed $(date)"
