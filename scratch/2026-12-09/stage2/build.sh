#!/bin/bash
# Stage-2 cases rebuilt (shade, autumn low flow, wetlandStorageK 600 s, liquidPrecipMultip) or built new (lemon_general_stream,
# slate_added_stream, slate_general_stream), each spun up on summa_r13p, round 13's binary. Then Slate's stage 1, one search at a
# time beside round 13: added-data (discharge + SNOTEL) seeds 42 and 43, then general (discharge + SWEML) once its obs file exists.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r13p
caffeinate -ims -w $$ & disown
L=$PWD/scratch/2026-12-09/stage2/logs; mkdir -p $L
step() { n=$1; shift; echo "$(date '+%a %H:%M') $n"; "$@" < /dev/null > $L/$n.log 2>&1 && echo "$(date '+%a %H:%M') $n done" || { echo "$(date '+%a %H:%M') $n failed"; return 1; }; }
while pgrep -f stream_shade.py > /dev/null; do sleep 30; done  # every domain's shade first
CASES="wolverine_stream_delta wolverine_general_stream gulkana_stream gulkana_general_stream lemon_stream_grus lemon_general_stream slate_added_stream slate_general_stream"
for c in $CASES; do step build_$c python build_cases.py cases.yaml $c; done
cd runs
for c in $CASES; do step spin_$c python spinup.py $c; done
slate1() {  # case seed targets...
  c=$1 s=$2; shift 2; n=calibration_r13; [ $s = 42 ] || n=calibration_r13_s$s
  step cal_${c}_$s python calibrate.py calibrate $c --search domain --population 32 --generations 15 --ranks 4 --seed $s --name $n --targets "$@" &&
  step eval_${c}_$s python calibrate.py evaluate $c --name $n --ranks 2 --jobs 2
}
slate1 slate_added_stream 42 discharge snotel_swe
slate1 slate_added_stream 43 discharge snotel_swe
until [ -s ../data/domain_SlateCreek/observations/calibration/slatecreek_sweml_swe.nc ]; do sleep 600; done
slate1 slate_general_stream 42 discharge sweml_swe
slate1 slate_general_stream 43 discharge sweml_swe
echo "$(date '+%a %H:%M') build and Slate stage 1 done"
