#!/bin/bash
# Slate trial 56 on summa_r13 (multi-calib d84c2165: reach-ice overflow 2dcb16c5 in), against its summa_r12 rerun
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_r13 OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
X="--aligned --targets discharge,stream_temperature,snotel_swe,modis_sca --extra scalarStreamLatInflowTemp --extra scalarStreamLatInflow --extra scalarStreamTemp --extra airtemp"
~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_org_pfwd calibration_r12 56 $X --label r13 > ../scratch/2026-12-07/slate_fig/rerun_r13.log 2>&1
echo "rerun exited $? $(date)"
