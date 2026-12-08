#!/bin/bash
# Both Wolverine stream cases rebuilt on the proglacial rule's lake (43,500 m2, 9.2 m) and spun up; summa_r12.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12
caffeinate -ims -w $$ & disown
L=$PWD/scratch/2026-12-08/proglacial_rule; step() { n=$1; shift; echo "$(date '+%m-%d %H:%M') $n"; "$@" < /dev/null > $L/rebuild_$n.log 2>&1 && echo "$(date '+%m-%d %H:%M') $n done" || { echo "$(date '+%m-%d %H:%M') $n failed"; exit 1; }; }
# step build_delta python build_cases.py cases.yaml wolverine_stream_delta
# step build_general python build_cases.py cases.yaml wolverine_general_stream
cd runs
step spinup_delta python spinup.py wolverine_stream_delta
step spinup_general python spinup.py wolverine_general_stream
echo "$(date '+%m-%d %H:%M') all done"
