#!/bin/bash
# the added-data glacier stream trials rerun --aligned on the current inputs (path up the bed under the ice, maps' permafrost start) for Figs 6-9
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1
export SUMMA_DIR=$HOME/Research/SummaSundials/summa_r11
X=""; for x in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamLatInflowTemp scalarAquiferTemp mLayerTemp; do X="$X --extra $x"; done
python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --aligned --label pfa < /dev/null > logs/2026-12-03/stream_permafrost/wolverine_stream_delta_pfa.log 2>&1 &
python rerun_trials.py gulkana_stream calibration_final 440 $X --aligned --label pfa < /dev/null > logs/2026-12-03/stream_permafrost/gulkana_stream_pfa.log 2>&1 &
wait; echo done
