#!/bin/bash
# the four glacier stream cases with the wetted width on (cases.yaml width_exp/ref_runoff, each gauge's b and mean runoff): rebuilt,
# spun up, and the figure trials rerun (Wolverine 420 and 454, Gulkana 440 and 465) on multi-calib 91dac5da's bin/
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/runs/logs/2026-12-02/stream_width; mkdir -p $L
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || { echo "$n failed"; return 1; }; }
step build python build_cases.py cases.yaml wolverine_stream_delta gulkana_stream wolverine_general_stream gulkana_general_stream || exit 1
cd runs
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamWetFrac scalarWetlandFullArea scalarLakeIceThick scalarLakeWhiteIceThick scalarSnowDepth scalarSWE; do X="$X --extra $v"; done
( step w_spin python spinup.py wolverine_stream_delta && step w python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --label delta_width ) &
( step g_spin python spinup.py gulkana_stream && step g python rerun_trials.py gulkana_stream calibration_final 440 $X --label fan_width ) &
( step wg_spin python spinup.py wolverine_general_stream && step wg python rerun_trials.py wolverine_general_stream calibration_s43 454 $X --aligned --label delta_width ) &
( step gg_spin python spinup.py gulkana_general_stream && step gg python rerun_trials.py gulkana_general_stream calibration_s43 465 $X --aligned --label fan_width ) &
wait
echo "$(date +%H:%M) done"
