#!/bin/bash
# The stream cases and their figure variants rebuilt on the final added-data cases (round 10b) and spun up, then the final balanced
# trials (wolverine_added_10b s43 420, gulkana_added_10b 440) rerun on them for Figs 2, 3 and 7 of glacier_forcing_runs.tex.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r10 OMPI_MCA_mpi_yield_when_idle=1
S=$PWD/scratch/2026-11-30/stream_final; L=$PWD/runs/logs/2026-11-30/stream_final; mkdir -p $L
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || { echo "$n failed"; return 1; }; }
step build python build_cases.py cases.yaml wolverine_stream_delta gulkana_stream || exit 1
step build_variants python $S/variants.py build || exit 1
cd runs
for c in wolverine_stream_delta gulkana_stream; do step spin_$c python spinup.py $c || exit 1; done
for v in wolverine_stream_lake gulkana_stream_fan gulkana_stream_nowet; do step spin_$v python $S/variants.py spin $v || exit 1; done
ln -sfn ../wolverine_added_10b/calibration_s43 wolverine_stream_delta/calibration_final
ln -sfn ../gulkana_added_10b/calibration gulkana_stream/calibration_final
X="--extra scalarStreamTemp --extra scalarStreamOutflow --extra scalarStreamLatInflow"
w() { l=$1; shift; step w_$l python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --label $l "$@"; }
g() { l=$1; shift; step g_$l python rerun_trials.py gulkana_stream calibration_final 440 $X --label $l "$@"; }
K="--inputs wolverine_stream_lake/summa_inputs"
w delta &
w nolake $K --set wetlandMaxArea=0 &
w fetch $K &
wait
w settle $K --set lakeFetch=0 &
w lake $K --set lakeFetch=0 --set wetlandSedConc=0 &
w infill $K --set lakeFetch=0 --set wetlandSedConc=0.0000562 --set wetlandSettleVel=1.0 &
wait
g nowet --inputs gulkana_stream_nowet/summa_inputs &
g fan --inputs gulkana_stream_fan/summa_inputs &
g scale --inputs gulkana_stream_fan/summa_inputs --set wetlandMaxArea=40000 --set wetlandFlatArea=53000 &
wait
echo "$(date +%H:%M) reruns done"
