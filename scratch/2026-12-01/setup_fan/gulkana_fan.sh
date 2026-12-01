#!/bin/bash
# Gulkana trial 440 on the rebuilt gulkana_stream (short tundra, the fan's area following its flow; workflow 020ce68), for Figs 3 and 9d
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/runs/logs/2026-12-01/setup_fan; mkdir -p $L; cd runs
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarLakeIceThick scalarWetlandFullArea; do X="$X --extra $v"; done
python rerun_trials.py gulkana_stream calibration_final 440 $X --label fan_setup < /dev/null > $L/fan_setup.log 2>&1 || echo "fan failed"
echo "$(date +%H:%M) done"
