#!/bin/bash
# lemon_grus_snow rebuilt with the rain multiplier line, spun up, and recalibrated (32 x 15, seeds 42 then 43, 4 ranks) on SUMMA branch
# rain-multiplier: upland snow 0.8-1.6 (the stakes' glacier snowfall at its top), liquidPrecipMultip 0.7-2.5. Replaces calibration_wgms.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_rain OMPI_MCA_mpi_yield_when_idle=1
C=lemon_grus_snow; L=$PWD/runs/logs/2026-12-02/lemon_rain; mkdir -p $L
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || { echo "$n failed"; exit 1; }; }
step build python build_cases.py cases.yaml $C
grep -q "^liquidPrecipMultip" runs/$C/summa_inputs/localParamInfo.txt || { echo "no rain line"; exit 1; }
cd runs
step spinup python spinup.py $C
for s in 42 43; do
  case $s in 42) n=calibration_rain;; *) n=calibration_rain_s$s;; esac
  step cal_$n python calibrate.py calibrate $C --search domain --population 32 --generations 15 --ranks 4 --seed $s --name $n
done
echo "$(date +%H:%M) done"
