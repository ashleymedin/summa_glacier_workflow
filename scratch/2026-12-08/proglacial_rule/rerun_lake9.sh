#!/bin/bash
# After rebuild_wolverine.sh: trial 133 (added-data) and 443 (general) on the rule's lake, 9.2 m deep, against the 2.25 m and
# Millan-basin reruns (stream_r12aq_rerun/sample_133_aq, calibration_r12_rerun/sample_443_ff); sediment not refitted yet; summa_r12.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12
caffeinate -ims -w $$ & disown
L=$PWD/scratch/2026-12-08/proglacial_rule; step() { n=$1; shift; echo "$(date '+%m-%d %H:%M') $n"; "$@" < /dev/null > $L/rerun_$n.log 2>&1 && echo "$(date '+%m-%d %H:%M') $n done" || { echo "$(date '+%m-%d %H:%M') $n failed"; exit 1; }; }
until grep -q "all done\|failed" $L/rebuild_wolverine.log 2>/dev/null; do sleep 60; done
grep -q failed $L/rebuild_wolverine.log && { echo "rebuild failed"; exit 1; }
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamWetFrac scalarWetlandFullArea scalarLakeIceThick scalarLakeWhiteIceThick scalarSnowDepth; do X="$X --extra $v"; done
cd runs
step w python rerun_trials.py wolverine_stream_delta stream_r12aq 133 $X --label lake9 --ranks 2
step wg python rerun_trials.py wolverine_general_stream calibration_r12 443 $X --aligned --label lake9 --ranks 2
echo "$(date '+%m-%d %H:%M') all done"
