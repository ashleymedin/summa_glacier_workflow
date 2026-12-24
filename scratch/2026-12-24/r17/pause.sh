#!/bin/bash
# Freezes the process trees of PIDS outside the hours they may run and continues them inside: pause.sh PID...
# They run before PAUSE, and from RESUME to END while on mains power. Keeps the computer awake only while they run; ends when the first PID does.
PAUSE=${PAUSE:-202612260730} RESUME=${RESUME:-202612272000} END=${END:-202612300730} EVERY=${EVERY:-30}
say() { echo "$(date '+%a %H:%M') $*"; }
tree() { local p; echo $1; for p in $(pgrep -P $1); do tree $p; done; }  # parents first
all() { for p in "$@"; do kill -0 $p 2>/dev/null && tree $p; done; }
may_run() {
  local n=$(date +%Y%m%d%H%M)
  [ $n -lt $PAUSE ] || { [ $n -ge $RESUME ] && [ $n -lt $END ] && pmset -g batt | grep -q "'AC Power'"; }
}
state=running caf=
say "pause watches $*: runs to $PAUSE, then $RESUME to $END on power"
while kill -0 $1 2>/dev/null; do
  if may_run; then
    [ $state = paused ] && { kill -CONT $(all "$@" | tail -r); state=running; say "continued"; }
    [ -n "$caf" ] && kill -0 $caf 2>/dev/null || { caffeinate -ims -w $$ & caf=$!; }
  elif [ $state = running ]; then
    for i in 1 2 3; do kill -STOP $(all "$@") 2>/dev/null; sleep 1; done  # again for any started meanwhile
    state=paused; say "paused"; [ -n "$caf" ] && kill $caf 2>/dev/null; caf=
  fi
  sleep $EVERY
done
say "pause ends: $1 is gone"
