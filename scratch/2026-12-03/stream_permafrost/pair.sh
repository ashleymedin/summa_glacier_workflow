#!/bin/bash
# a glacier stream case spun up and its figure trial rerun twice on multi-calib 01ed6791 (summa_r11): c01 from the inputs
# before the permafrost start (summa_inputs_prepf), then pf from soil_permafrost.py's cold state (in summa_inputs on entry).
# Usage: pair.sh <case> <search> <trial> [--aligned]. Leaves summa_inputs on pf (spun) and summa_inputs_c01 the baseline.
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1
export SUMMA_DIR=$HOME/Research/SummaSundials/summa_r11
C=$1; N=$2; T=$3; A=$4; L=$PWD/logs/2026-12-03/stream_permafrost; mkdir -p $L
X=""; for x in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamLatInflowTemp scalarAquiferTemp mLayerTemp mLayerVolFracIce mLayerVolFracLiq; do X="$X --extra $x"; done
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || { echo "$n failed"; exit 1; }; }
[ -d $C/summa_inputs_prepf ] || { echo "no $C/summa_inputs_prepf"; exit 1; }
mv $C/summa_inputs $C/summa_inputs_pf && cp -Rp $C/summa_inputs_prepf $C/summa_inputs
step ${C}_spin_c01 python spinup.py $C && step ${C}_c01 python rerun_trials.py $C $N $T $X $A --label c01
mv $C/summa_inputs $C/summa_inputs_c01 && mv $C/summa_inputs_pf $C/summa_inputs
step ${C}_spin_pf python spinup.py $C && step ${C}_pf python rerun_trials.py $C $N $T $X $A --label pf
echo "$(date +%H:%M) $C done"
