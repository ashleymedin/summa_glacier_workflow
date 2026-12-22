#!/bin/bash
# Reruns one trial with the reach heat terms on the SUMMA build that reads the channel roughness from the topology: [B=<build folder> T=<label>] run.sh <round> <trial> <case> ...
cd "$(dirname "$0")/../../../runs"; L=$(cd ../scratch/2026-12-22/roughness && pwd); r=$1; n=$2; shift 2
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/${B:-summa_mann}
X=""; for v in $(sed -n 's/^X="".*in \(.*\)\\$/\1/p; s/^  \(scalar.*\)\\$/\1/p; s/^  \(scalar.*\); do X=.*/\1/p' ../scratch/2026-12-22/rerun_picks.sh); do X="$X --extra $v"; done
for c in "$@"; do ( python rerun_trials.py $c $r $n $X --label ${T:-rough} --ranks 2 < /dev/null > $L/${T:-rough}_$c.log 2>&1; echo "$c exit $?" ) & done; wait
