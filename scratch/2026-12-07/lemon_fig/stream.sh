#!/bin/bash
# Lemon stream case (rebuilt 7 Dec, upland_precip total) on the added-data trial 342, summa_r12 as its parent, for lemon_best (g, h) and lemon_end (b).
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12 OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
L=../scratch/2026-12-07/lemon_fig
python spinup.py lemon_stream_grus < /dev/null > $L/stream_spinup.log 2>&1 || { echo "spin-up failed $(date)"; exit 1; }
ln -sfn ../lemon_grus_snow/calibration_pm_s43 lemon_stream_grus/calibration_pm_s43
X="--extra scalarStreamTemp --extra scalarStreamOutflow --extra scalarStreamLatInflow --extra scalarLakeIceThick --extra scalarWetlandFullArea"
python rerun_trials.py lemon_stream_grus calibration_pm_s43 342 $X --ranks 2 --label lakes < /dev/null > $L/stream_rerun.log 2>&1 && echo "stream rerun done $(date)" || echo "stream rerun failed $(date)"
