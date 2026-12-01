#!/bin/bash
# After the white-ice restore fix (summa_chain 38c1bbbe): trial 458 on the five-lake inputs, and the 60-day groundwater window on the one-lake ones.
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_chain OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/logs/2026-12-01/lemon_lakes; mkdir -p $L
X="--extra scalarStreamTemp --extra scalarStreamOutflow --extra scalarStreamLatInflow --extra scalarLakeIceThick --extra scalarWetlandFullArea"
python rerun_trials.py lemon_stream_grus calibration_snow 458 $X --label lakes < /dev/null > $L/lakes2.log 2>&1 &
python rerun_trials.py lemon_stream_grus calibration_snow 458 $X --inputs lemon_stream_grus/summa_inputs_win60 --label win60 < /dev/null > $L/win60.log 2>&1 &
wait; grep -h "failed\|KGE\|kge" $L/lakes2.log $L/win60.log | head
