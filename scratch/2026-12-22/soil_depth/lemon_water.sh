#!/bin/bash
# Lemon Creek's trial 819 at the measured width and 1.5 m of soil, with more rain, more upland snow, or both: lemon_water.sh
cd "$(dirname "$0")/../../../runs"; L=$(cd ../scratch/2026-12-22/soil_depth && pwd)
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r16t
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamLatInflowTemp scalarAquiferTemp scalarAquiferBaseflow; do X="$X --extra $v"; done
r() { l=$1; shift; python rerun_trials.py lemon_stream_grus_w_s6 onestage 819 $X "$@" --label $l --ranks 2 < /dev/null > $L/lemon_$l.log 2>&1; echo "$l exit $?"; }
r rain --pin liquidPrecipMultip=1.86 & r snow --pin frozenPrecipMultip@upland=1.7 & r both --pin liquidPrecipMultip=1.86 --pin frozenPrecipMultip@upland=1.7 & wait
