#!/bin/bash
# covers.sh with the fan's snowfall on the 0.002 m-1 gradient from its HRU (1322 m) down to the fan (1170 m), x0.70: added 0.70, general 4.78 x 0.70
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_covers OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/logs/2026-12-02/stream_width
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamWetFrac scalarWetlandFullArea scalarLakeIceThick scalarLakeWhiteIceThick scalarSnowDepth; do X="$X --extra $v"; done
r() { lab=$1; shift; python rerun_trials.py "$@" $X --label $lab < /dev/null > $L/${1}_$lab.log 2>&1; echo "$(date +%H:%M) $1 $lab $?"; }
r cov_p07 gulkana_stream calibration_final 440 --pin frozenPrecipMultip@wetland=0.70 &
r cov_p07 gulkana_general_stream calibration_s43 465 --aligned --pin frozenPrecipMultip@wetland=3.35 &
r cov_scour gulkana_general_stream calibration_s43 465 --aligned --pin frozenPrecipMultip@wetland=2.39 &
wait; echo "$(date +%H:%M) done"
