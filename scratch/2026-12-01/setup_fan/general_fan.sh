#!/bin/bash
# gulkana_general_stream (forefield.py's fan, the reach growing from its head) spun up, then general trial 465 rerun on it, raw forcing so
# the fan and reach take the upland's snowfall multiplier (tie_open_water)
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/runs/logs/2026-12-01/setup_fan; mkdir -p $L; cd runs
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || { echo "$n failed"; exit 1; }; }
[ -e gulkana_general_stream/calibration_s43 ] || ln -s ../gulkana_general/calibration_s43 gulkana_general_stream/calibration_s43
step spinup python spinup.py gulkana_general_stream
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarLakeIceThick scalarWetlandFullArea; do X="$X --extra $v"; done
step general python rerun_trials.py gulkana_general_stream calibration_s43 465 $X --aligned --label fan
echo "$(date +%H:%M) done"
