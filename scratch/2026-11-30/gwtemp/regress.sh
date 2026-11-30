#!/bin/bash
# Trial 420 (lake, fetch) on SUMMA gw-temp with gwTemp soilBase: should match stream_final's fetch rerun.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_gwmix OMPI_MCA_mpi_yield_when_idle=1
cd runs; X="--extra scalarStreamTemp --extra scalarStreamOutflow --extra scalarStreamLatInflow"
python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --label fetch_gwsplit --inputs ../scratch/2026-11-30/gwtemp/inputs_regress < /dev/null > logs/2026-11-30/gwtemp/regress.log 2>&1 || echo failed
echo "$(date +%H:%M) done"
