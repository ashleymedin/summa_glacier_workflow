#!/bin/bash
# f_impede between 4 and 14 on branch macropore-liquid, after jobs3
cd "$(dirname "$0")"; export DISCHARGE_METRIC=nse
until [ $(grep -c ' exit ' logs/jobs3.log) -ge 13 ]; do sleep 5; done
SUMMA_DIR=$HOME/Research/SummaSundials/summa_mpliq ./run.sh < jobs4 > logs/jobs4.log 2>&1
