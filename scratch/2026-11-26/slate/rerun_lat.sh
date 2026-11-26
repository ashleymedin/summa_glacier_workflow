#!/bin/bash
# slate_stream_lat cheap trial 70 rerun with daily output, the soil's lateral baseflow and ET added
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_r10 OMPI_MCA_mpi_yield_when_idle=1
~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_lat cheap 70 --extra scalarTotalET --extra scalarSoilBaseflow --ranks 2 > ../scratch/2026-11-26/slate/rerun_lat.log 2>&1
