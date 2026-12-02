#!/bin/bash
# SUMMA grounded-cover + width-cover (worktree summa_covers: d4d05938 with 9d24a5df, a test build, not a branch) with the wetted width on:
# the four figure trials, and Gulkana's fans with the snowfall halved (scour) and/or the low-flow area A0 at 10,000 m2 (a0)
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_covers OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/logs/2026-12-02/stream_width
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamWetFrac scalarWetlandFullArea scalarLakeIceThick scalarLakeWhiteIceThick scalarSnowDepth; do X="$X --extra $v"; done
r() { lab=$1; shift; python rerun_trials.py "$@" $X --label $lab < /dev/null > $L/${1}_$lab.log 2>&1; echo "$(date +%H:%M) $1 $lab $?"; }
r cov wolverine_stream_delta calibration_final 420 &
r cov wolverine_general_stream calibration_s43 454 --aligned &
r cov gulkana_stream calibration_final 440 &
r cov_scour gulkana_stream calibration_final 440 --pin frozenPrecipMultip@wetland=0.5 &
r cov_a0 gulkana_stream calibration_final 440 --pin wetlandMaxArea@wetland=10000 &
r cov_a0_scour gulkana_stream calibration_final 440 --pin wetlandMaxArea@wetland=10000 --pin frozenPrecipMultip@wetland=0.5 &
r cov gulkana_general_stream calibration_s43 465 --aligned &
r cov_a0 gulkana_general_stream calibration_s43 465 --aligned --pin wetlandMaxArea@wetland=10000 &
wait; echo "$(date +%H:%M) done"
