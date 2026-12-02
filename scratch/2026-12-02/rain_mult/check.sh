#!/bin/bash
# Lemon trial 458: multi-calib binary against the rain-multiplier binary at its default, and with liquidPrecipMultip 1.5
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/logs/2026-12-02/rain_mult; mkdir -p $L; c=lemon_grus_snow; S=$HOME/Research/SummaSundials
d=$c/summa_inputs_rain1.5; rm -rf $d; cp -R $c/summa_inputs $d
sed -i '' "/^frozenPrecipMultip /a\\
liquidPrecipMultip        |       1.5000 |       0.5000 |       3.0000
" $d/localParamInfo.txt; grep -q "^liquidPrecipMultip  *|  *1.5000" $d/localParamInfo.txt || exit 1
r() { lab=$1 dir=$2; shift 2; SUMMA_DIR=$dir python rerun_trials.py $c calibration 458 "$@" --label $lab < /dev/null > $L/$lab.log 2>&1; echo "$(date +%H:%M) $lab $?"; }
r mc $S/summa & r rain1 $S/summa_rain & r rain1.5 $S/summa_rain --inputs $d & wait; echo "$(date +%H:%M) done"
