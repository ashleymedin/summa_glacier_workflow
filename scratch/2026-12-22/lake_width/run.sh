#!/bin/bash
# Reruns one trial on the width and lake-depth test cases with the reach heat terms, as rerun_picks.sh (label heat): run.sh <round> <trial> <case> ...
cd "$(dirname "$0")/../../../runs"; L=$(cd ../scratch/2026-12-22/lake_width && pwd); r=$1; n=$2; shift 2
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r16t
X=""; for v in $(sed -n 's/^X="".*in \(.*\)\\$/\1/p; s/^  \(scalar.*\)\\$/\1/p; s/^  \(scalar.*\); do X=.*/\1/p' ../scratch/2026-12-22/rerun_picks.sh); do X="$X --extra $v"; done
for c in "$@"; do ( python rerun_trials.py $c $r $n $X --label heat --ranks 2 < /dev/null > $L/$c.log 2>&1; echo "$c exit $?" ) & done; wait
