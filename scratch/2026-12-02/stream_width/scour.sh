#!/bin/bash
# grounded-cover and width with the fan's snowfall halved, for wind scour of the bare plain: added 1.0 -> 0.5, general tied 4.78 -> 2.39
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_grounded OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/logs/2026-12-02/stream_width
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamWetFrac scalarWetlandFullArea scalarLakeIceThick scalarLakeWhiteIceThick scalarSnowDepth; do X="$X --extra $v"; done
python rerun_trials.py gulkana_stream calibration_final 440 $X --label scour --pin frozenPrecipMultip@wetland=0.5 < /dev/null > $L/g_scour.log 2>&1 &
python rerun_trials.py gulkana_general_stream calibration_s43 465 $X --aligned --label scour --pin frozenPrecipMultip@wetland=2.39 < /dev/null > $L/gg_scour.log 2>&1 &
wait; echo "$(date +%H:%M) scour done"
