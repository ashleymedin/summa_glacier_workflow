#!/bin/bash
# the four glacier stream figure trials as stream_shade's shd, on multi-calib f653168a plus the mat runoff (worktree summa_mat, 0bc9c645)
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1
export SUMMA_DIR=$HOME/Research/SummaSundials/summa_mat
caffeinate -ims -w $$ & disown
S=$PWD/../scratch/2026-12-03/stream_shade; L=$PWD/../scratch/2026-12-03/runoff_mat
X="--aligned"; for x in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamLatInflowTemp scalarAquiferTemp mLayerTemp mLayerVolFracIce mLayerVolFracLiq scalarRunoffMatHeat scalarSurfaceRunoff; do X="$X --extra $x"; done
python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --inputs $S/inputs_wolverine_stream_delta --label mat > $L/glacier_wsd.log 2>&1 &
python rerun_trials.py gulkana_stream calibration_final 440 $X --inputs $S/inputs_gulkana_stream --label mat > $L/glacier_gs.log 2>&1 &
python rerun_trials.py wolverine_general_stream calibration_s43 454 $X --inputs $S/inputs_wolverine_general_stream --label mat > $L/glacier_wgs.log 2>&1 &
python rerun_trials.py gulkana_general_stream calibration_s43 465 $X --inputs $S/inputs_gulkana_general_stream --label mat > $L/glacier_ggs.log 2>&1 &
wait
