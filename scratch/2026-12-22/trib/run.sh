#!/bin/bash
# Reruns trial 1048 (seed 43) on the tributary test cases with the reach heat terms, as rerun_picks.sh did on the parent (label heat): run.sh <case> ...
cd "$(dirname "$0")/../../../runs"; L=$(cd ../scratch/2026-12-22/trib && pwd)
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r16t
X=""; for v in $(sed -n 's/^X="".*in \(.*\)\\$/\1/p; s/^  \(scalar.*\)\\$/\1/p; s/^  \(scalar.*\); do X=.*/\1/p' ../scratch/2026-12-22/rerun_picks.sh); do X="$X --extra $v"; done
for c in "$@"; do ( python rerun_trials.py $c onestage_s43 1048 $X --label heat --ranks 2 < /dev/null > $L/$c.log 2>&1; echo "$c exit $?" ) & done; wait
