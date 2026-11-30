#!/bin/bash
# Trial 420 on stream_final's build without the bedrock (deepTherml none, spun-up state stripped of it), with the lake (fetch) and without.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_perched OMPI_MCA_mpi_yield_when_idle=1
S=$PWD/scratch/2026-11-30/ablation; L=$PWD/runs/logs/2026-11-30/ablation; mkdir -p $L; cd runs
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || { echo "$n failed"; return 1; }; }
I=$S/inputs/none; rm -rf $I; mkdir -p $S/inputs; cp -R wolverine_stream_lake/summa_inputs $I
sed -i '' "s/^deepTherml  *bedrockLyrs/deepTherml                      none/" $I/modelDecisions.txt
python ../scratch/2026-11-26/wolv_deeptherml/strip_bedrock.py wolverine_stream_lake/summa_inputs/coldState.nc $I/coldState.nc
X="--extra scalarStreamTemp --extra scalarStreamOutflow --extra scalarStreamLatInflow"
w() { l=$1; shift; step w_$l python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --label $l "$@"; }
w fetch_none --inputs $I &
w nolake_none --inputs $I --set wetlandMaxArea=0 &
wait
echo "$(date +%H:%M) done"
