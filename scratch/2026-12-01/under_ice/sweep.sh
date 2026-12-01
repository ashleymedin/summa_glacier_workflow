#!/bin/bash
# Trial 420's delta case on multi-calib 8b9070dc, gwTemp airTemp: C_ATGW 0.3 and 0.7 (default 0.5), gwTempWindow 2 and 14 d (case 7 d)
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
S=$PWD/scratch/2026-12-01/under_ice; L=$PWD/runs/logs/2026-12-01/under_ice_sweep; mkdir -p $L; cd runs
D=$S/inputs_sweep; rm -rf $D; cp -R wolverine_stream_delta/summa_inputs $D
printf 'C_ATGW                    |       0.5000 |       0.0000 |       1.0000\n' >> $D/basinParamInfo.txt
X="--extra scalarStreamTemp --extra scalarLakeIceThick"
r() { l=$1; shift; python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --inputs $D --label $l "$@" < /dev/null > $L/$l.log 2>&1 || echo "$l failed"; }
r atgw03_ui --set C_ATGW=0.3 & r atgw07_ui --set C_ATGW=0.7 & r win2_ui --set gwTempWindow=2 & r win14_ui --set gwTempWindow=14 &
wait; echo "$(date +%H:%M) sweep done"
