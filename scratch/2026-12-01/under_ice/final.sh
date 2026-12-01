#!/bin/bash
# Stream cases on SUMMA multi-calib with the under-ice merge (3441fd3a) and gwTemp airTemp (workflow 5fe455a): spun up again, then
# the trials of Figs 2, 3 and 7 rerun as *_ui; Gulkana's fan also under gwTemp soilBase and aquiferTemp for Fig 3f.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
S=$PWD/scratch/2026-12-01/under_ice; V=$PWD/scratch/2026-11-30/stream_final/variants.py; L=$PWD/runs/logs/2026-12-01/under_ice_final; mkdir -p $L
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || { echo "$n failed"; return 1; }; }
cd runs
for c in wolverine_stream_delta gulkana_stream; do step spin_$c python spinup.py $c || exit 1; done
for v in wolverine_stream_lake gulkana_stream_fan gulkana_stream_nowet; do step spin_$v python $V spin $v || exit 1; done
cp gulkana_stream_fan/summa_inputs/coldState.nc gulkana_stream_fan/summa_inputs_lines/coldState.nc
D=$S/inputs_final; rm -rf $D; mkdir -p $D
for opt in soilBase aquiferTemp; do
  cp -R gulkana_stream_fan/summa_inputs $D/$opt
  sed -i '' "s/^gwTemp  *airTemp/gwTemp                          $opt/" $D/$opt/modelDecisions.txt
done
X="--extra scalarStreamTemp --extra scalarStreamOutflow --extra scalarStreamLatInflow --extra scalarLakeIceThick"
w() { l=$1; shift; step w_$l python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --label $l "$@"; }
g() { l=$1; shift; step g_$l python rerun_trials.py gulkana_stream calibration_final 440 $X --label $l "$@"; }
K="--inputs wolverine_stream_lake/summa_inputs"
w delta_ui &
w nolake_ui $K --set wetlandMaxArea=0 &
w fetch_ui $K &
wait
g nowet_ui --inputs gulkana_stream_nowet/summa_inputs &
g fan_ui --inputs gulkana_stream_fan/summa_inputs &
g scale_ui --inputs gulkana_stream_fan/summa_inputs_lines --set wetlandMaxArea=40000 --set wetlandFlatArea=53000 &
wait
for opt in soilBase aquiferTemp; do g fan_ui_$opt --inputs $D/$opt & done
wait
echo "$(date +%H:%M) reruns done"
