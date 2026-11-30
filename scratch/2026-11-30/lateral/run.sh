#!/bin/bash
# Trial 420 on SUMMA branch lateral-inflow: the head wetland (the delta, else the lake) takes wetlandLandFrac of the GRU's land
# runoff; 0 on the delta case is the regression against stream_final's delta rerun.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_reach OMPI_MCA_mpi_yield_when_idle=1
S=$PWD/scratch/2026-11-30/lateral; L=$PWD/runs/logs/2026-11-30/lateral; mkdir -p $L; cd runs
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || echo "$n failed"; }
mk() { rm -rf $2; cp -R $1 $2; sed -i '' '/^wetlandPoolCooling /a\
wetlandLandFrac           |       0.0000 |       0.0000 |       1.0000
' $2/localParamInfo.txt; }
mk wolverine_stream_delta/summa_inputs $S/inputs_delta
mk wolverine_stream_lake/summa_inputs $S/inputs_lake
X="--extra scalarStreamTemp --extra scalarStreamOutflow --extra scalarStreamLatInflow"
w() { l=$1; shift; step $l python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --label $l "$@"; }
w delta_land0 --inputs $S/inputs_delta --set wetlandLandFrac=0 &
w delta_land1 --inputs $S/inputs_delta --set wetlandLandFrac=1 &
w delta_land0.5 --inputs $S/inputs_delta --set wetlandLandFrac=0.5 &
w fetch_land1 --inputs $S/inputs_lake --set wetlandLandFrac=1 &
wait
echo "$(date +%H:%M) done"
