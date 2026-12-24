#!/bin/bash
# Lemon's round 16 picks before and after branch macropore-liquid, and the added-data Wolverine and Gulkana picks after: last.sh ADDED_NAME ADDED_PICK GENERAL_NAME GENERAL_PICK
cd "$(dirname "$0")"; export DISCHARGE_METRIC=nse
printf "lemon_grus_snow $1 $2 ctl\nlemon_general_grus $3 $4 ctl\n" | SUMMA_DIR=$HOME/Research/SummaSundials/summa ./run.sh > logs/last_ctl.log 2>&1
printf "lemon_grus_snow $1 $2 liq2\nlemon_general_grus $3 $4 liq2\nwolverine_added_10b calibration_r17 423 liq2\ngulkana_added_10b calibration_r17_s43 414 liq2\n" | SUMMA_DIR=$HOME/Research/SummaSundials/summa_mpliq ./run.sh > logs/last.log 2>&1
