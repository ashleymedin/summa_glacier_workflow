#!/bin/bash
# Lemon added pick 819 on the slope sunlight build: control, PRISM-scaled precipitation, and PRISM with the rain and upland snowfall multipliers at 1: run.sh
T=$(cd "$(dirname "$0")" && pwd); cd "$T/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa
caffeinate -ims -w $$ & disown
one() { l=$1; shift; python rerun_trials.py lemon_stream_grus onestage 819 --label $l --ranks 2 "$@" < /dev/null > $T/$l.log 2>&1; echo "$l exit $?"; }
P="--forcing $T/forcing --inputs $T/inputs"
one sun & one prism $P & one prism1 $P --pin liquidPrecipMultip=1 --pin frozenPrecipMultip@upland=1 & wait
