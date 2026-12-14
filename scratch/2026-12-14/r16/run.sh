#!/bin/bash
# Round 16: round 15 (summa_r14, spin-ups kept) without flow_low in stage 1; discharge (NSE) + mass target only. Paper-1 cases, Wolverine then Gulkana.
# Wolverine general seed 42 is calibration_r15_noflow (11 Dec, same setup). Two searches at a time, each evaluated, then post_merge (picks, reruns, glacier change).
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r14
caffeinate -ims -w $$ & disown
R=$PWD/../scratch/2026-12-14/r16; L=$R/logs; mkdir -p $L; export L
cal() {  # case seed mass_target
  c=$1 s=$2 m=$3; n=calibration_r16; [ $s = 42 ] || n=calibration_r16_s$s
  python calibrate.py calibrate $c --search domain --population 32 --generations 15 --ranks 4 --seed $s --name $n --targets discharge $m \
    < /dev/null > $L/cal_${c}_$s.log 2>&1 || { echo "$(date '+%a %H:%M') $c $n calibration exited $?"; return; }
  python calibrate.py evaluate $c --name $n --targets discharge $m --ranks 2 --jobs 2 < /dev/null > $L/eval_${c}_$s.log 2>&1 || echo "$(date '+%a %H:%M') $c $n evaluation exited $?"
  echo "$(date '+%a %H:%M') $c $n done"
}
export -f cal
echo "$(date '+%a %H:%M') round 16 start"
printf "%s\n" "wolverine_added_10b 42 mass_balance" "wolverine_added_10b 43 mass_balance" "wolverine_general 43 wgms_amce" \
  "gulkana_added_10b 42 mass_balance" "gulkana_added_10b 43 mass_balance" "gulkana_general 42 wgms_amce" "gulkana_general 43 wgms_amce" \
  | xargs -P 2 -L 1 bash -c 'cal $0 $1 $2'
echo "$(date '+%a %H:%M') stage 1 done"
mkdir -p logs/2026-12-14r16
for c in wolverine_added_10b wolverine_general gulkana_added_10b gulkana_general; do
  n1=calibration_r16; [ $c = wolverine_general ] && n1=calibration_r15_noflow
  python ../scratch/2026-12-10/r15/post_merge.py $c 2026-12-14r16 $n1 calibration_r16_s43 --skip-evaluate > logs/2026-12-14r16/post_driver_$c.log 2>&1 < /dev/null
  echo "$(date '+%a %H:%M') $c post $?"
done
echo "$(date '+%a %H:%M') round 16 done"
