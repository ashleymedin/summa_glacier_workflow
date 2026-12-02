#!/bin/bash
# Gulkana's fans with the wetted width on SUMMA grounded-cover (summa_grounded, d4d05938 on 91dac5da): $1 the label, further args rerun_trials options
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_grounded OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/logs/2026-12-02/stream_width; lab=$1; shift
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamWetFrac scalarWetlandFullArea scalarLakeIceThick scalarLakeWhiteIceThick scalarSnowDepth; do X="$X --extra $v"; done
python rerun_trials.py gulkana_stream calibration_final 440 $X --label $lab "$@" < /dev/null > $L/g_$lab.log 2>&1 &
python rerun_trials.py gulkana_general_stream calibration_s43 465 $X --aligned --label $lab "$@" < /dev/null > $L/gg_$lab.log 2>&1 &
wait; echo "$(date +%H:%M) $lab done"
