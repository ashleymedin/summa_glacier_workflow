#!/bin/bash
# Lemon added pick 819 on the slope sunlight build with rain at the stakes' mean factor over the basin (1.43), faster glacier stores and quicker upland runoff, and both: run.sh
T=$(cd "$(dirname "$0")" && pwd); cd "$T/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa
caffeinate -ims -w $$ & disown
one() { l=$1; shift; python rerun_trials.py lemon_stream_grus onestage 819 --label $l --ranks 2 "$@" < /dev/null > $T/$l.log 2>&1; echo "$l exit $?"; }
R="--pin liquidPrecipMultip=1.43"; K="--pin glacStor_kIce=0.4 --pin glacStor_kSnow=0.4 --pin glacStor_kFirn=0.4 --pin qSurfScale=1.5"
one rain143 $R & one fast $K & one rain143fast $R $K & wait
