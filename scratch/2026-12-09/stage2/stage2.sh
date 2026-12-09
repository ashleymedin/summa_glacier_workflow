#!/bin/bash
# Stage 2 on all eight stream cases once round 13 (pid $1) and Slate's stage 1 (build.sh, pid $2) have ended. Each stage-1 case's
# pick (pick.py: most balanced of both seeds with autumn low flow within 1.5x the gauge), then the stream case pinned on it with
# aquiferBaseflowRate, aquiferBaseflowExp, the pooling and the outlet depth (where a range) free, scored on water temperature and the
# autumn low flow; 16 x 10, three searches at a time, each evaluated with discharge too. summa_r13p.
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r13p
caffeinate -ims -w $$ & disown
S=$PWD/../scratch/2026-12-09/stage2; L=$S/logs; mkdir -p $L
while kill -0 $1 2>/dev/null || kill -0 $2 2>/dev/null; do sleep 600; done
echo "$(date '+%a %H:%M') stage 1 ended"
O=data/domain_%s/observations/calibration/USGS_%s_daily_flow.nc
# stage-1 case, stream case, gauge domain, gauge, gauge reach
PAIRS="wolverine_added_10b:wolverine_stream_delta:Wolverine:15236900:1
wolverine_general:wolverine_general_stream:Wolverine:15236900:1
gulkana_added_10b:gulkana_stream:Gulkana:15478040:1
gulkana_general:gulkana_general_stream:Gulkana:15478040:1
lemon_grus_snow:lemon_stream_grus:LemonCreek:15052000:3
lemon_general_grus:lemon_general_stream:LemonCreek:15052000:3
slate_added_stream:slate_added_stream:SlateCreek:15564879:3
slate_general_stream:slate_general_stream:SlateCreek:15564879:3"
for p in $PAIRS; do IFS=: read one two dom g r <<< "$p"
  [ -s $S/picks/$one.json ] || python $S/pick.py $one calibration_r13 calibration_r13_s43 --obs $(printf $O $dom $g) --reach $r > $L/pick_$one.log 2>&1 \
    || echo "$(date '+%a %H:%M') pick $one failed"
done
echo "$(date '+%a %H:%M') picks done"; grep -h "pick " $L/pick_*.log
stage2() {
  IFS=: read one two dom g r <<< "$1"
  read n s < <(python -c "import json; p=json.load(open('$S/picks/$one.json'))['pick']; print(p['name'], p['sample'])") || { echo "$two: no pick"; return; }
  [ $one = $two ] || ln -sfn ../$one/$n $two/$n
  python calibrate.py calibrate $two --search stream --pin-trial $n:$s --free aquiferBaseflowRate aquiferBaseflowExp \
    --targets stream_temperature flow_low --population 16 --generations 10 --ranks 4 --name stage2_r13 < /dev/null > $L/stage2_$two.log 2>&1 \
    || { echo "$(date '+%a %H:%M') $two stage 2 exited $?"; return; }
  python calibrate.py evaluate $two --name stage2_r13 --targets discharge stream_temperature flow_low --ranks 2 --jobs 1 < /dev/null > $L/eval2_$two.log 2>&1 \
    || echo "$(date '+%a %H:%M') $two evaluation exited $?"
  echo "$(date '+%a %H:%M') $two stage 2 done (pinned $n:$s)"
}
export -f stage2; export S L
echo "$PAIRS" | xargs -P 3 -I{} bash -c 'stage2 {}'
echo "$(date '+%a %H:%M') stage 2 done"
