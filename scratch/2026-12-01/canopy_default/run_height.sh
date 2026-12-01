#!/bin/bash
# paper-1 balanced trials with the mixed tundra at 0.5/0.05 m only (Gulkana general has no tundra), multi-calib 8b9070dc
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python; L=../scratch/2026-12-01/canopy_default; I=$L/inputs_height
caffeinate -ims -w $$ & disown
$PY rerun_trials.py wolverine_general calibration_s43 454 --aligned --label mc_height --inputs $I/wolverine_general > $L/wolverine_general_height.log 2>&1 &
$PY rerun_trials.py wolverine_added_10b calibration_s43 420 --aligned --label mc_height --inputs $I/wolverine_added_10b > $L/wolverine_added_10b_height.log 2>&1 &
wait
$PY rerun_trials.py gulkana_added_10b calibration 440 --aligned --label mc_height --inputs $I/gulkana_added_10b > $L/gulkana_added_10b_height.log 2>&1
