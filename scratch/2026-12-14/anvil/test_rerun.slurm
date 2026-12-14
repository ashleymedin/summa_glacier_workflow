#!/bin/bash
#SBATCH --account=ees250064
#SBATCH --partition=shared
#SBATCH --ntasks=2
#SBATCH --time=0:40:00
#SBATCH --job-name=glacier-test
#SBATCH --output=%x-%j.out
# Reruns Wolverine general trial 392 (calibration_r15_noflow) to check the Anvil build reproduces the laptop's objectives.
source $(dirname $0)/env.anvil.bash 2>/dev/null || source $SLURM_SUBMIT_DIR/env.anvil.bash
cd $G/runs
python rerun_trials.py wolverine_general calibration_r15_noflow 392 --aligned --label anvil --ranks 2 --targets discharge,wgms_amce
