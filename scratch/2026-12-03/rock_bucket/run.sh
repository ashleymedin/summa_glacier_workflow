#!/bin/bash
# the four glacier stream cases, each spun up and its figure trial rerun per SUMMA build: base = multi-calib 4b7e6a3b,
# rock = the bucket's heat brought to the top bedrock layer's temperature each step, melt = rock + snow on open stream water
# melting into it (both branch rock-bucket, summa_rock). Usage: run.sh <label> <summa dir>; one label at a time, they share the spin-up
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$2 OMPI_MCA_mpi_yield_when_idle=1
v=$1; L=$PWD/logs/2026-12-03/rock_bucket; mkdir -p $L
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || { echo "$n failed"; return 1; }; }
X=""; for x in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamWetFrac scalarWetlandFullArea scalarLakeIceThick scalarLakeWhiteIceThick scalarSnowDepth scalarAquiferTemp scalarHypTemp; do X="$X --extra $x"; done
( step w_spin_$v python spinup.py wolverine_stream_delta && step w_$v python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --label $v ) &
( step g_spin_$v python spinup.py gulkana_stream && step g_$v python rerun_trials.py gulkana_stream calibration_final 440 $X --label $v ) &
( step wg_spin_$v python spinup.py wolverine_general_stream && step wg_$v python rerun_trials.py wolverine_general_stream calibration_s43 454 $X --aligned --label $v ) &
( step gg_spin_$v python spinup.py gulkana_general_stream && step gg_$v python rerun_trials.py gulkana_general_stream calibration_s43 465 $X --aligned --label $v ) &
wait
echo "$(date +%H:%M) $v done"
