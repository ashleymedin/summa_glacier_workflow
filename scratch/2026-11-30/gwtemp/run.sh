#!/bin/bash
# gwTemp = aquiferTemp on SUMMA branch gw-temp, bedrock kept (deepTherml bedrockLyrs): the young-water store at three mixing depths
# (gwMixDepth 0 = the whole aquifer, 0.2 and 0.05 m), Gulkana's fan (trial 440) and Wolverine's lake (trial 420).
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_gwmix OMPI_MCA_mpi_yield_when_idle=1
S=$PWD/scratch/2026-11-30/gwtemp; L=$PWD/runs/logs/2026-11-30/gwtemp; mkdir -p $L; cd runs
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || echo "$n failed"; }
mk() {  # inputs with the young-water store
  rm -rf $2; cp -R $1 $2
  echo "gwTemp                          aquiferTemp     ! temperature of the groundwater reaching the channel" >> $2/modelDecisions.txt
  sed -i '' '/^wetlandPoolCooling /a\
gwMixDepth                |       0.0000 |       0.0000 |      10.0000
' $2/localParamInfo.txt
}
mk gulkana_stream_fan/summa_inputs $S/inputs_gulkana
mk wolverine_stream_lake/summa_inputs $S/inputs_wolverine
X="--extra scalarStreamTemp --extra scalarStreamOutflow --extra scalarStreamLatInflow --extra scalarAquiferTemp"
for d in 0 0.2 0.05; do step g_mix$d python rerun_trials.py gulkana_stream calibration_final 440 $X --label fan_mix$d --inputs $S/inputs_gulkana --set gwMixDepth=$d & done
wait
for d in 0 0.2 0.05; do step w_mix$d python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --label fetch_mix$d --inputs $S/inputs_wolverine --set gwMixDepth=$d & done
wait
echo "$(date +%H:%M) done"
