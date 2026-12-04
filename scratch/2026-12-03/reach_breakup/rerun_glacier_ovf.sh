#!/bin/bash
# Wolverine 420, Gulkana 440 and Lemon 458 stream trials on <summa dir> $1 with label $2, with the reach ice, depth and bed ice
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1
export SUMMA_DIR=$1
caffeinate -ims -w $$ & disown
L=$PWD/../scratch/2026-12-03/stream_shade; B=$PWD/../scratch/2026-12-03/reach_breakup
X="--aligned"; for x in scalarStreamTemp scalarStreamOutflow scalarStreamDepth scalarStreamVelocity scalarLakeIceThick scalarLakeLiqDepth; do X="$X --extra $x"; done
[ "$2" != mc ] && X="$X --extra scalarStreamBedIce --extra scalarStreamBedIceHeat"
python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --inputs $L/inputs_wolverine_stream_delta --label $2 > $B/glacier_$2_w.log 2>&1 &
python rerun_trials.py gulkana_stream calibration_final 440 $X --inputs $L/inputs_gulkana_stream --label $2 > $B/glacier_$2_g.log 2>&1 &
python rerun_trials.py lemon_stream_grus calibration_snow 458 $X --label $2 > $B/glacier_$2_l.log 2>&1 &
wait
