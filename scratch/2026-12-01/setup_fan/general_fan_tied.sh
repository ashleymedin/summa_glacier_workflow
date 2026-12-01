#!/bin/bash
# general trial 465 rerun on gulkana_general_stream with the fan and reach at the upland's raw snowfall multiplier (tie_open_water);
# the SWE balance failure there (2006-05-23) was a binary from before SUMMA 38c1bbbe, which saves the flooded snow with the restore state
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/logs/2026-12-01/setup_fan; mkdir -p $L
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || { echo "$n failed"; exit 1; }; }
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarLakeIceThick scalarWetlandFullArea; do X="$X --extra $v"; done
step general_tied python rerun_trials.py gulkana_general_stream calibration_s43 465 $X --aligned --label fan_tied
echo "$(date +%H:%M) done"
