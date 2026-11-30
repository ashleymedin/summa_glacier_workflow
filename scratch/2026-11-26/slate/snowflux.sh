#!/bin/bash
# cheap_perched trial 89 (bedrockLyrs) rerun with the snow and canopy fluxes, to see where HRU 7's winter snowfall goes
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_perched OMPI_MCA_mpi_yield_when_idle=1
X="--extra scalarCanopySublimation --extra scalarGroundSublimation --extra scalarCanopySnowUnloading --extra scalarThroughfallSnow --extra scalarCanopyIce --extra scalarSnowDrainage --ranks 2"
~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_lat cheap_perched 89 $X --label snowflux > ../scratch/2026-11-26/slate/snowflux.log 2>&1
