#!/bin/bash
# After the Slate controls: both HRU layouts, Gulkana and Wolverine on branch macropore-liquid (macropore flow on the liquid water, with the ice factor)
cd "$(dirname "$0")"; export DISCHARGE_METRIC=nse
until [ $(grep -c ' exit ' logs/jobs2_ctl.log) -ge 3 ]; do sleep 5; done
SUMMA_DIR=$HOME/Research/SummaSundials/summa_mpliq ./run.sh < jobs3 > logs/jobs3.log 2>&1
