#!/bin/bash
# Lemon added pick 819 on the slope sunlight build, rain scaled by the stakes' factors or by the gauges, rain multiplier 1, with its own stores and with the faster ones of lemon_summer/run.sh: run.sh
T=$(cd "$(dirname "$0")" && pwd); cd "$T/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa
caffeinate -ims -w $$ & disown
one() { l=$1; shift; python rerun_trials.py lemon_stream_grus onestage 819 --label $l --ranks 2 --pin liquidPrecipMultip=1 "$@" < /dev/null > $T/$l.log 2>&1; echo "$l exit $?"; }
K="--pin glacStor_kIce=0.4 --pin glacStor_kSnow=0.4 --pin glacStor_kFirn=0.4 --pin qSurfScale=1.5"
for k in stakes gauge; do one rain_$k --forcing $T/forcing_$k & one rain_${k}_fast --forcing $T/forcing_$k $K & done; wait
