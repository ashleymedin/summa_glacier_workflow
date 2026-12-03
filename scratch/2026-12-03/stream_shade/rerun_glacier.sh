#!/bin/bash
# the four glacier stream figure trials with the map shade on multi-calib f653168a, from their spun permafrost start (pf, not
# spun again with the shade); wolverine_stream_delta also at shade 0 (sh0) to check the build against pf on summa_r11
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1
export SUMMA_DIR=$HOME/Research/SummaSundials/summa
caffeinate -ims -w $$ & disown
L=$PWD/../scratch/2026-12-03/stream_shade
X="--aligned"; for x in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamLatInflowTemp scalarAquiferTemp mLayerTemp mLayerVolFracIce mLayerVolFracLiq; do X="$X --extra $x"; done
python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --inputs $L/inputs_wolverine_stream_delta --label shd > $L/glacier_wsd.log 2>&1 &
python rerun_trials.py gulkana_stream calibration_final 440 $X --inputs $L/inputs_gulkana_stream --label shd > $L/glacier_gs.log 2>&1 &
python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --label sh0 > $L/glacier_wsd0.log 2>&1 &
wait
python rerun_trials.py wolverine_general_stream calibration_s43 454 $X --inputs $L/inputs_wolverine_general_stream --label shd > $L/glacier_wgs.log 2>&1 &
python rerun_trials.py gulkana_general_stream calibration_s43 465 $X --inputs $L/inputs_gulkana_general_stream --label shd > $L/glacier_ggs.log 2>&1 &
wait
