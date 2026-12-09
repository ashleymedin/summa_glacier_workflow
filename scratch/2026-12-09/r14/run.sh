#!/bin/bash
# Round 14: snow conductivity from Sturm et al. (1997) (thCondSnow strm1997) everywhere but Slate's added-data setup (fixed 0.06,
# SNOTEL 958); otherwise round 13 (upland rain and snow multipliers apart). Binary summa_r14 = multi-calib ca7ceb78.
# 1. every case spun up again (5 at a time); 2. stage 1, 32 x 15, seeds 42 and 43, two searches at a time, each evaluated: the paper's
# four, then Lemon's two, then Slate's two; 3. stage 2 on the eight stream cases as stage2/stage2.sh (picks in r14/picks).
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r14
caffeinate -ims -w $$ & disown
R=$PWD/../scratch/2026-12-09/r14; L=$R/logs; P=$R/picks; mkdir -p $L $P; export L
spin() { python spinup.py $1 < /dev/null > $L/spin_$1.log 2>&1 && echo "$(date '+%a %H:%M') spin $1 done" || echo "$(date '+%a %H:%M') spin $1 exited $?"; }
cal() {  # case seed [targets...]
  c=$1 s=$2; shift 2; n=calibration_r14; [ $s = 42 ] || n=calibration_r14_s$s
  python calibrate.py calibrate $c --search domain --population 32 --generations 15 --ranks 4 --seed $s --name $n ${1:+--targets "$@"} \
    < /dev/null > $L/cal_${c}_$s.log 2>&1 || { echo "$(date '+%a %H:%M') $c $n calibration exited $?"; return; }
  python calibrate.py evaluate $c --name $n --ranks 2 --jobs 2 < /dev/null > $L/eval_${c}_$s.log 2>&1 || echo "$(date '+%a %H:%M') $c $n evaluation exited $?"
  echo "$(date '+%a %H:%M') $c $n done"
}
export -f spin cal
echo "$(date '+%a %H:%M') round 14 start"
printf "%s\n" wolverine_added_10b wolverine_general gulkana_added_10b gulkana_general lemon_grus_snow lemon_general_grus slate_added_stream \
  slate_general_stream wolverine_stream_delta wolverine_general_stream gulkana_stream gulkana_general_stream lemon_stream_grus lemon_general_stream \
  | xargs -P 5 -I{} bash -c 'spin {}'
for c in wolverine_added_10b wolverine_general gulkana_added_10b gulkana_general lemon_grus_snow lemon_general_grus; do
  for s in 42 43; do echo "$c $s"; done; done | xargs -P 2 -L 1 bash -c 'cal $0 $1'
printf "%s\n" "slate_added_stream 42 discharge snotel_swe" "slate_added_stream 43 discharge snotel_swe" \
  "slate_general_stream 42 discharge sweml_swe" "slate_general_stream 43 discharge sweml_swe" | xargs -P 2 -L 1 bash -c 'cal $0 $1 $2 $3'
echo "$(date '+%a %H:%M') stage 1 done"
O=data/domain_%s/observations/calibration/USGS_%s_daily_flow.nc
PAIRS="wolverine_added_10b:wolverine_stream_delta:Wolverine:15236900:1
wolverine_general:wolverine_general_stream:Wolverine:15236900:1
gulkana_added_10b:gulkana_stream:Gulkana:15478040:1
gulkana_general:gulkana_general_stream:Gulkana:15478040:1
lemon_grus_snow:lemon_stream_grus:LemonCreek:15052000:3
lemon_general_grus:lemon_general_stream:LemonCreek:15052000:3
slate_added_stream:slate_added_stream:SlateCreek:15564879:3
slate_general_stream:slate_general_stream:SlateCreek:15564879:3"
for p in $PAIRS; do IFS=: read one two dom g r <<< "$p"
  [ -s $P/$one.json ] || python $R/pick.py $one calibration_r14 calibration_r14_s43 --obs $(printf $O $dom $g) --reach $r > $L/pick_$one.log 2>&1 \
    || echo "$(date '+%a %H:%M') pick $one failed"
done
echo "$(date '+%a %H:%M') picks done"; grep -h "pick " $L/pick_*.log
stage2() {
  IFS=: read one two dom g r <<< "$1"
  read n s < <(python -c "import json; p=json.load(open('$P/$one.json'))['pick']; print(p['name'], p['sample'])") || { echo "$two: no pick"; return; }
  [ $one = $two ] || ln -sfn ../$one/$n $two/$n
  python calibrate.py calibrate $two --search stream --pin-trial $n:$s --free aquiferBaseflowRate aquiferBaseflowExp \
    --targets stream_temperature flow_low --population 16 --generations 10 --ranks 4 --name stage2_r14 < /dev/null > $L/stage2_$two.log 2>&1 \
    || { echo "$(date '+%a %H:%M') $two stage 2 exited $?"; return; }
  python calibrate.py evaluate $two --name stage2_r14 --targets discharge stream_temperature flow_low --ranks 2 --jobs 1 < /dev/null > $L/eval2_$two.log 2>&1 \
    || echo "$(date '+%a %H:%M') $two evaluation exited $?"
  echo "$(date '+%a %H:%M') $two stage 2 done (pinned $n:$s)"
}
export -f stage2; export P
echo "$PAIRS" | xargs -P 3 -I{} bash -c 'stage2 {}'
echo "$(date '+%a %H:%M') round 14 done"
