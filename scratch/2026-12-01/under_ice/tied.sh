#!/bin/bash
# Figs 2 and 3's stream reruns again as *_uis, the lake, delta, fan and reach on the upland's snowfall multiplier (rerun_trials ties it,
# workflow 8ded1e4); spin-ups from final.sh (they run at the default parameters)
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
S=$PWD/scratch/2026-12-01/under_ice; L=$PWD/runs/logs/2026-12-01/under_ice_tied; mkdir -p $L; D=$S/inputs_final
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || { echo "$n failed"; return 1; }; }
cd runs
X="--extra scalarStreamTemp --extra scalarStreamOutflow --extra scalarStreamLatInflow --extra scalarLakeIceThick"
w() { l=$1; shift; step w_$l python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --label $l "$@"; }
g() { l=$1; shift; step g_$l python rerun_trials.py gulkana_stream calibration_final 440 $X --label $l "$@"; }
K="--inputs wolverine_stream_lake/summa_inputs"
w delta_uis & w nolake_uis $K --set wetlandMaxArea=0 & w fetch_uis $K &
wait
g nowet_uis --inputs gulkana_stream_nowet/summa_inputs & g fan_uis --inputs gulkana_stream_fan/summa_inputs &
g scale_uis --inputs gulkana_stream_fan/summa_inputs_lines --set wetlandMaxArea=40000 --set wetlandFlatArea=53000 &
wait
for opt in soilBase aquiferTemp; do g fan_uis_$opt --inputs $D/$opt & done
wait
echo "$(date +%H:%M) reruns done"
