#!/bin/bash
# balanced trials of Slate's two setups (pick.py), rerun with every target scored, for plot_slate_runs.py
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python; L=../scratch/2026-12-01/slate_setups
X="--aligned --targets discharge,stream_temperature,snotel_swe,modis_sca --extra scalarStreamLatInflowTemp --extra scalarStreamLatInflow --extra scalarStreamTemp --extra airtemp"
$PY rerun_trials.py slate_stream_short mc_added ${1:-35} $X > $L/rerun_added.log 2>&1 &
$PY rerun_trials.py slate_stream_short mc_general ${2:-88} $X > $L/rerun_general.log 2>&1 &
wait
