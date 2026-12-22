#!/bin/bash
# After rerun_picks.sh: the same 16t picks scored by the driver (label aligned, and aligned_cal over the calibration years alone), for the four basin figures.
cd "$(dirname "$0")/../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r16t
L=$(cd ../scratch/2026-12-22 && pwd)
while [ "$(wc -l < $L/rerun_picks.done 2>/dev/null || echo 0)" -lt 8 ] && pgrep -f rerun_picks.sh >/dev/null; do sleep 20; done
one() { # case targets
  read -r n s <<< "$(python -W ignore -c "import post_merge as p; b=p.merged_picks('$1',['onestage','onestage_s43'])[0]['balanced']; print(*b)")"
  python rerun_trials.py $1 $n $s --targets $2 --aligned --extra scalarGlceMelt --extra scalarStreamTemp --label aligned --ranks 2 < /dev/null > $L/aligned_$1.log 2>&1; a=$?
  python rerun_trials.py $1 $n $s --targets $2 --aligned --calibration-years --extra scalarGlceMelt --extra scalarStreamTemp --label aligned_cal --ranks 2 < /dev/null > $L/aligned_cal_$1.log 2>&1
  echo "$1 $n $s exit $a $?" >> $L/rerun_aligned.done
}
for c in wolverine_stream_delta wolverine_general_stream gulkana_stream gulkana_general_stream lemon_stream_grus lemon_general_stream; do one $c discharge,stream_temperature,mass_balance,wgms_amce; done
one slate_added_stream discharge,stream_temperature,snotel_swe
one slate_general_stream discharge,stream_temperature,sweml_swe
cat $L/rerun_picks.done $L/rerun_aligned.done
