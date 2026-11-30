#!/bin/bash
# After lemon_post.py exits: the held-out stakes file takes WY2022's summer survey (11 May - 20 Oct 2022, after the calibration years),
# trial 458's held-out aligned rerun and Fig 11 are redone, and both fronts re-evaluated (the old evaluations kept as *_stakes2023).
cd "$(dirname "$0")/../../runs"
PY=/Users/amedin/miniconda3/envs/glacier/bin/python; L=logs/2026-11-30lemon_stakes2022; C=lemon_grus_snow
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r10 OMPI_MCA_mpi_yield_when_idle=1
mkdir -p $L
while pgrep -f "lemon_post.py" > /dev/null; do sleep 300; done
echo "start $(date)"
$PY ../scratch/2026-11-25/lemon_obs_windows.py > $L/obs_windows.log 2>&1 || exit 1
mv $C/calibration_rerun/sample_458_aligned $C/calibration_rerun/sample_458_aligned_stakes2023
mv $C/calibration_rerun/sample_458_aligned_settings $C/calibration_rerun/sample_458_aligned_settings_stakes2023
$PY rerun_trials.py $C calibration 458 --targets discharge,mass_balance,wgms_amce --aligned --extra scalarGlceMelt --label aligned --ranks 2 > $L/rerun_458.log 2>&1
$PY ../scratch/2026-11-30/plot_lemon_runs.py $HOME/Research/USask/Writeups/summa_sundials_svn/coldstream/streamtemp/figs/lemon_best.pdf \
  $C:calibration:458:Added-data lemon_general_grus:cheap_adv:6:General > $L/plot.log 2>&1
for n in calibration calibration_s43; do
  mv $C/${n}_evaluation $C/${n}_evaluation_stakes2023
  $PY calibrate.py evaluate $C --name $n --ranks 2 --jobs 2 < /dev/null > $L/evaluate_$n.log 2>&1
done
echo "done $(date)"
