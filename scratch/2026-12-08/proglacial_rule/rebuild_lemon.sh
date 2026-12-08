#!/bin/bash
# lemon_stream_grus rebuilt on the proglacial rule's lakes (three Thomas lakes, no bed lakes) and spun up; summa_r12.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12
caffeinate -ims -w $$ & disown
L=$PWD/scratch/2026-12-08/proglacial_rule; step() { n=$1; shift; echo "$(date '+%m-%d %H:%M') $n"; "$@" < /dev/null > $L/rebuild_$n.log 2>&1 && echo "$(date '+%m-%d %H:%M') $n done" || { echo "$(date '+%m-%d %H:%M') $n failed"; exit 1; }; }
step build_lemon python build_cases.py cases.yaml lemon_stream_grus
cd runs
step spinup_lemon python spinup.py lemon_stream_grus
echo "$(date '+%m-%d %H:%M') all done"
