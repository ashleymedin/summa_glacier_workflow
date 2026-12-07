#!/bin/bash
# Slate round 12: balanced (56) and best-discharge (158) trials rerun with every target scored, for plot_slate_runs.py
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_r12 OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
PY=~/miniconda3/envs/glacier/bin/python; L=../scratch/2026-12-07/slate_fig
X="--aligned --targets discharge,stream_temperature,snotel_swe,modis_sca --extra scalarStreamLatInflowTemp --extra scalarStreamLatInflow --extra scalarStreamTemp --extra airtemp"
$PY rerun_trials.py slate_stream_org_pfwd calibration_r12 56 158 --jobs 2 $X > $L/rerun.log 2>&1
echo "rerun exited $? $(date)"
