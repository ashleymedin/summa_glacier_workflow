#!/bin/bash
# 17 again on Gulkana's added-data case, both seeds, with the glacier snowfall ratios counted from the summer minimum (calibration_r17b, _s43): search, evaluation, picks and reruns. Same settings as run.sh.
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r17
D=$PWD/../scratch/2026-12-24/r17; L=$D/logs; c=gulkana_added_10b
say() { echo "$(date '+%a %H:%M') $*"; }
one() {  # seed name
  nice -n 5 python calibrate.py calibrate $c --search domain --population 32 --generations 15 --ranks 4 --seed $1 --name $2 --targets discharge mass_balance < /dev/null > $L/cal_${c}_$2.log 2>&1
  x=$?; say "$c $2 calibration exit $x"; [ $x = 0 ] || return
  nice -n 5 python calibrate.py evaluate $c --name $2 --targets discharge mass_balance --ranks 2 --jobs 3 < /dev/null > $L/eval_${c}_$2.log 2>&1; say "$c $2 evaluation exit $?"
}
say start; one 42 calibration_r17b & one 43 calibration_r17b_s43 & wait
mkdir -p logs/2026-12-24r17b
nice -n 5 python post_merge.py $c 2026-12-24r17b calibration_r17b calibration_r17b_s43 --skip-evaluate > logs/2026-12-24r17b/post_driver.log 2>&1 < /dev/null; say "$c post exit $?"
python -W ignore $D/table.py > $D/table_b.txt 2> $L/table_b.err; say done
