#!/bin/bash
# SUMMA branch grounded-cover (worktree summa_grounded): a wetland's snow floods into white ice only while its cover holds less water than
# the outlet depth. Trials 440 and 420 on the stream cases' inputs from before the grow rebuild ($1 holds gulkana_stream/ and
# wolverine_stream_delta/), against their fan_setup and delta_tundra reruns
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_grounded OMPI_MCA_mpi_yield_when_idle=1
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarWetlandFullArea scalarLakeIceThick scalarLakeWhiteIceThick scalarSnowDepth scalarLakeLiqDepth; do X="$X --extra $v"; done
python rerun_trials.py gulkana_stream calibration_final 440 $X --label grounded --inputs "$1/gulkana_stream" &
python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --label grounded --inputs "$1/wolverine_stream_delta" &
wait
