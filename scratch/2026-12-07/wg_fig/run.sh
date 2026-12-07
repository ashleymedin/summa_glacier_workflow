#!/bin/bash
# glacier_forcing_runs.tex Wolverine/Gulkana/Slate figures on round 12: the stream searches' balanced trials (Wolverine stream_r12 83 pinned
# at added 457, Gulkana 76 pinned at 444), the general round-12 trials (Wolverine 443, Gulkana 457 seed 43) on the rebuilt general stream
# cases at default stream parameters, all on summa_r12; Slate's r13 search balanced trial 131 on summa_r13.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1
export SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12
caffeinate -ims -w $$ & disown
L=$PWD/scratch/2026-12-07/wg_fig; step() { n=$1; shift; echo "$(date '+%H:%M') $n"; "$@" < /dev/null > $L/$n.log 2>&1 && echo "$(date '+%H:%M') $n done" || { echo "$(date '+%H:%M') $n failed"; return 1; }; }
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamWetFrac scalarWetlandFullArea scalarLakeIceThick scalarLakeWhiteIceThick scalarSnowDepth; do X="$X --extra $v"; done
step build python build_cases.py cases.yaml wolverine_general_stream gulkana_general_stream || exit 1
cd runs
ln -sfn ../wolverine_general/calibration_r12 wolverine_general_stream/calibration_r12
ln -sfn ../gulkana_general/calibration_r12_s43 gulkana_general_stream/calibration_r12_s43
( step w python rerun_trials.py wolverine_stream_delta stream_r12 83 $X --label r12 ) &
( step g python rerun_trials.py gulkana_stream stream_r12 76 $X --label r12 ) &
wait
( step wg_spin python spinup.py wolverine_general_stream && step wg python rerun_trials.py wolverine_general_stream calibration_r12 443 $X --aligned --label r12 ) &
( step gg_spin python spinup.py gulkana_general_stream && step gg python rerun_trials.py gulkana_general_stream calibration_r12_s43 457 $X --aligned --label r12 ) &
( SUMMA_DIR=$HOME/Research/SummaSundials/summa_r13 step s python rerun_trials.py slate_stream_org_pfwd calibration_r13 131 --aligned \
    --targets discharge,stream_temperature,snotel_swe,modis_sca --extra scalarStreamLatInflowTemp --extra scalarStreamLatInflow --extra scalarStreamTemp --extra airtemp ) &
wait
echo "$(date '+%H:%M') all done"
