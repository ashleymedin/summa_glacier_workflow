#!/bin/bash
# Stream searches pinned to the round 12 paper trials: wolverine_stream_delta (WY2006-22, evaluated to Sep 2026) and gulkana_stream
# (WY2006 only, the year of its temperature record, Feb-Aug 2006; no evaluation), 12 x 8, 3 ranks, on summa_r12. Waits for round 12
# (pid $1); pick.py writes picks.txt, each parent's balanced trial of the merged two-seed front ("<parent> <calibration>:<trial>"; an
# existing picks.txt is kept); then waits for Lemon's second seed to start and fewer than 2 searches to run. The cases are rebuilt
# (parents' precipMultip) and spun up.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12 OMPI_MCA_mpi_yield_when_idle=1
S=$PWD/scratch/2026-12-04/streams; L=$PWD/runs/logs/2026-12-04streams; mkdir -p $L
step() { n=$1; shift; echo "$(date '+%m-%d %H:%M') $n"; "$@" < /dev/null > $L/$n.log 2>&1 || { echo "$n failed"; return 1; }; }
[ -n "$1" ] && while kill -0 $1 2>/dev/null; do sleep 120; done
echo "round 12 finished $(date)"
[ -e $S/picks.txt ] || python $S/pick.py || { echo "pick failed"; exit 1; }
cat $S/picks.txt
pick() { awk -v p=$1 '$1 == p {print $2}' $S/picks.txt; }
W=$(pick wolverine_added_10b); G=$(pick gulkana_added_10b)
[ -n "$W" ] && [ -n "$G" ] || { echo "picks.txt lacks a parent"; exit 1; }
until [ -e runs/logs/2026-12-04pm/started_calibration_pm_s43 ]; do sleep 300; done
while [ $(pgrep -f "calibrate.py calibrate" | wc -l) -ge 2 ]; do sleep 300; done
caffeinate -ims -w $$ & disown
step build python build_cases.py cases.yaml wolverine_stream_delta gulkana_stream || exit 1
cd runs
for c in wolverine_stream_delta gulkana_stream; do
  grep -q "^gwTemp  *aquiferTemp" $c/summa_inputs/modelDecisions.txt && grep -q "^hyporhTdyn  *bedStore" $c/summa_inputs/modelDecisions.txt \
    || { echo "$c decisions not aquiferTemp/bedStore"; exit 1; }
  grep -q "^precipMultip " $c/summa_inputs/localParamInfo.txt || { echo "$c has no precipMultip line"; exit 1; }
done
step spin_w python spinup.py wolverine_stream_delta & step spin_g python spinup.py gulkana_stream & wait
ln -sfn ../wolverine_added_10b/${W%%:*} wolverine_stream_delta/pin_r12
ln -sfn ../gulkana_added_10b/${G%%:*} gulkana_stream/pin_r12
search() { c=$1; pin=$2; shift 2
  step search_$c python calibrate.py calibrate $c --search stream --population 12 --generations 8 --ranks 3 --pin-trial pin_r12:${pin#*:} --name stream_r12 "$@"; }
(search wolverine_stream_delta $W && step evaluate_w python calibrate.py evaluate wolverine_stream_delta --name stream_r12 --ranks 2 --jobs 2) &
sleep 600; while [ $(pgrep -f "calibrate.py calibrate" | wc -l) -ge 3 ]; do sleep 300; done
search gulkana_stream $G --cal-end 2006-09-30 &
wait
echo "streams done $(date)"
