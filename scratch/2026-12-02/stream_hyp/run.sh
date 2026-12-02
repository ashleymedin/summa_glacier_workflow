#!/bin/bash
# The four stream figure trials on the hyporheic-store build (summa_hyp): hyporhTdyn bedStore (hypFrac 0.2 of the reach inflow
# through the bed's top layer and back) against none, on the bed-path cases of stream_bed/ with gwTemp soilBase
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_hyp OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/logs/2026-12-02/stream_hyp
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamWetFrac scalarWetlandFullArea scalarLakeIceThick scalarLakeWhiteIceThick scalarSnowDepth scalarHypTemp; do X="$X --extra $v"; done
for c in wolverine_stream_delta wolverine_general_stream gulkana_stream gulkana_general_stream; do
  for h in none bedStore; do
    d=$c/summa_inputs_hyp$h; rm -rf $d; cp -R $c/summa_inputs $d
    sed -i '' "s/^hyporhTdyn  *proxy  */hyporhTdyn                      $h        /" $d/modelDecisions.txt
    grep -q "^hyporhTdyn  *$h" $d/modelDecisions.txt || { echo "hyporhTdyn not set in $d"; exit 1; }
  done
done
r() { lab=$1; h=$2; shift 2; python rerun_trials.py "$@" --inputs $1/summa_inputs_hyp$h $X --label $lab < /dev/null > $L/${1}_$lab.log 2>&1; echo "$(date +%H:%M) $1 $lab $?"; }
for h in none bedStore; do
  r hyp_$h $h wolverine_stream_delta calibration_final 420 &
  r hyp_$h $h wolverine_general_stream calibration_s43 454 --aligned &
  r hyp_$h $h gulkana_stream calibration_final 440 &
  r hyp_$h $h gulkana_general_stream calibration_s43 465 --aligned &
done
wait; echo "$(date +%H:%M) done"
