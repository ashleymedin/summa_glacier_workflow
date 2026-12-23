#!/bin/bash
# After the first spin-ups: Lemon's widths once its running reruns (PIDs given) end, its spin-ups, then the tributary cases: finish.sh <pid> ...
cd "$(dirname "$0")/../../.."; L=$PWD/scratch/2026-12-24/usgs_widths; export PATH=$HOME/miniconda3/envs/glacier/bin:$PATH
for p in "$@"; do while kill -0 $p 2>/dev/null; do sleep 5; done; done
python $L/apply.py lemon > $L/apply_lemon.log 2>&1 || { echo "lemon widths failed"; exit 1; }
cd runs; for c in lemon_stream_grus lemon_general_stream; do (python spinup.py $c > $L/spinup_$c.log 2>&1; echo "$c exit $?") & done; wait; cd ..
while pgrep -f "spinup.py wolverine" > /dev/null; do sleep 5; done
bash scratch/2026-12-23/tributary/build.sh > $L/trib.log 2>&1; echo "tributaries exit $?"
