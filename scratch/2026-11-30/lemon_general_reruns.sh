#!/bin/bash
# After lemon_post.py (lemon_grus_snow) exits: lemon_general_grus cheap_adv's balanced trial 75 (lemon_post.merged_picks) rerun with daily output
# and glacier grids, then aligned over all years and over the calibration years, as lemon_post does for the added-data trial; 2 ranks.
cd "$(dirname "$0")/../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_adv OMPI_MCA_mpi_yield_when_idle=1
while pgrep -f "lemon_post.py lemon_grus_snow" > /dev/null; do sleep 300; done
echo "start $(date)"
C=lemon_general_grus; A="--targets discharge,mass_balance,wgms_amce --aligned --extra scalarGlceMelt --ranks 2"
python rerun_trials.py $C cheap_adv 75 --ranks 2 &&
python rerun_trials.py $C cheap_adv 75 $A --label aligned &&
python rerun_trials.py $C cheap_adv 75 $A --calibration-years --label aligned_cal && echo "done $(date)" || echo "failed $(date)"
