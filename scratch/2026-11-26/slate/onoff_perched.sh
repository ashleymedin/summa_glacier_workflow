#!/bin/bash
# deep thermal on/off with lateral flow (perched-frost build): spin up slate_stream_lat_none, then cheap_perched trials 89 and 93 under bedrockLyrs and none
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_perched OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python; L=../scratch/2026-11-26/slate
X="--extra scalarTotalET --extra scalarSoilBaseflow --ranks 2"
$PY spinup.py slate_stream_lat_none > $L/spinup_lat_none.log 2>&1 &
$PY rerun_trials.py slate_stream_lat cheap_perched 89 93 $X --jobs 2 --label bedrock > $L/onoff_perched_bedrock.log 2>&1
wait
$PY rerun_trials.py slate_stream_lat cheap_perched 89 93 $X --jobs 2 --label none --inputs slate_stream_lat_none/summa_inputs > $L/onoff_perched_none.log 2>&1
