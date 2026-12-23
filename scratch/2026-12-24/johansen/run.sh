#!/bin/bash
# Current glacier-basin picks with thCondSoil funcSoilWet (label soilw) and johansen75 (label joh75): one build, one copy of the inputs, nothing refitted.
cd "$(dirname "$0")/../../../runs"; export L=$(cd ../scratch/2026-12-24/johansen && pwd)
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 OMP_NUM_THREADS=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_soilk
caffeinate -ims -w $$ & disown
for c in wolverine_added_10b wolverine_general gulkana_added_10b gulkana_general lemon_stream_grus lemon_general_stream; do for k in soilw:funcSoilWet joh75:johansen75; do
  T=$L/inputs/${k%%:*}/$c; mkdir -p $T; cp -R $c/summa_inputs/. $T/; sed -i '' -E "s/^(thCondSoil +)[^ ]+/\1${k##*:}/" $T/modelDecisions.txt; done; done
one() { sleep $5; s=$SECONDS; nice -n 5 python rerun_trials.py $1 $2 $3 --inputs $L/inputs/$4/$1 --label $4 --ranks 2 --extra mLayerTemp --extra scalarTotalSoilIce < /dev/null > $L/$1_$3_$4.log 2>&1; echo "$1 $3 $4 exit $? $((SECONDS-s)) s"; }; export -f one
i=0; for r in "lemon_stream_grus onestage 819" "lemon_general_stream onestage 625" "wolverine_added_10b calibration_r16 464" "wolverine_general calibration_r15_noflow 392" \
  "gulkana_added_10b calibration_r16_s43 434" "gulkana_added_10b calibration_r16_s43 261" "gulkana_general calibration_r16 461"; do for k in soilw joh75; do echo "$r $k $((i++ % 4 * 3))"; done; done | xargs -P 4 -L 1 bash -c 'one $0 $1 $2 $3 $4'
