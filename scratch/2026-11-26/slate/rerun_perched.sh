#!/bin/bash
# slate_stream_lat cheap trial 70 on the perched-frost build (lateral flow above an ice-held soil base)
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_perched OMPI_MCA_mpi_yield_when_idle=1
~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_lat cheap 70 --extra scalarTotalET --extra scalarSoilBaseflow --ranks 2 --label perched > ../scratch/2026-11-26/slate/rerun_perched.log 2>&1
