#!/bin/bash
# slate added-data trial 35 with its water balance by HRU (daily means)
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
E=""; for v in scalarTotalET scalarTotalRunoff scalarSurfaceRunoff scalarSoilBaseflow scalarSoilDrainage scalarTotalSoilWat scalarTotalSoilIce \
  scalarInfiltration scalarCanopySublimation scalarGroundSublimation scalarCanopyTranspiration scalarGroundEvaporation scalarCanopyEvaporation; do E="$E --extra $v"; done
~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_short mc_added 35 --label water $E
