#!/bin/bash
# The four stream figure trials on the covers build (grounded-cover + width-cover) with an energy-conserving groundwater temperature:
# gwTemp soilBase (the deepest wet soil layer) and aquiferTemp (a well-mixed bucket recharged at that temperature), against airTemp (_cov)
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_covers OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/logs/2026-12-02/stream_gw
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamWetFrac scalarWetlandFullArea scalarLakeIceThick scalarLakeWhiteIceThick scalarSnowDepth; do X="$X --extra $v"; done
for c in wolverine_stream_delta wolverine_general_stream gulkana_stream gulkana_general_stream; do
  for g in soilBase aquiferTemp; do
    d=$c/summa_inputs_gw$g; rm -rf $d; cp -R $c/summa_inputs $d
    sed -i '' "s/^gwTemp  *airTemp /gwTemp                          $g /" $d/modelDecisions.txt
    grep -q "^gwTemp  *$g" $d/modelDecisions.txt || { echo "gwTemp not set in $d"; exit 1; }
  done
done
r() { lab=$1; g=$2; shift 2; python rerun_trials.py "$@" --inputs $1/summa_inputs_gw$g $X --label $lab < /dev/null > $L/${1}_$lab.log 2>&1; echo "$(date +%H:%M) $1 $lab $?"; }
for g in soilBase aquiferTemp; do
  r cov_$g $g wolverine_stream_delta calibration_final 420 &
  r cov_$g $g wolverine_general_stream calibration_s43 454 --aligned &
  r cov_$g $g gulkana_stream calibration_final 440 &
  r cov_$g $g gulkana_general_stream calibration_s43 465 --aligned &
done
wait; echo "$(date +%H:%M) done"
