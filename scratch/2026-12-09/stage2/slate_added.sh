#!/bin/bash
# Slate's added-data stage 1 again with snow conductivity fixed at 0.06 (SNOTEL 958, scratch/2026-12-09/snow_k): rebuild, spin-up,
# then seeds 42 and 43 on discharge + SNOTEL SWE, as build.sh.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r13p
caffeinate -ims -w $$ & disown
L=$PWD/scratch/2026-12-09/stage2/logs; mkdir -p $L
step() { n=$1; shift; echo "$(date '+%a %H:%M') $n"; "$@" < /dev/null > $L/$n.log 2>&1 && echo "$(date '+%a %H:%M') $n done" || { echo "$(date '+%a %H:%M') $n failed"; return 1; }; }
c=slate_added_stream
step build_${c}_k06 python build_cases.py cases.yaml $c || exit 1
cd runs
step spin_${c}_k06 python spinup.py $c || exit 1
for s in 42 43; do n=calibration_r13; [ $s = 42 ] || n=calibration_r13_s$s
  step cal_${c}_$s python calibrate.py calibrate $c --search domain --population 32 --generations 15 --ranks 4 --seed $s --name $n --targets discharge snotel_swe &&
  step eval_${c}_$s python calibrate.py evaluate $c --name $n --ranks 2 --jobs 2
done
echo "$(date '+%a %H:%M') $c stage 1 done"
