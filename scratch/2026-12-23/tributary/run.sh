#!/bin/bash
# A trial rerun on the bank-snow build at streamSnowWidth W (0 = no snow over the reach, - = the case's own by HRU), label T: [T=<label>] run.sh <case> <round> <trial> <W> [rerun_trials options]
cd "$(dirname "$0")/../../../runs"; L=$(cd ../scratch/2026-12-23/tributary && pwd); c=$1 r=$2 n=$3 w=$4; shift 4
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_bank
grep -q '^streamSnowWidth' $c/summa_inputs/localParamInfo.txt || echo "streamSnowWidth           |     0.000000 |       0.0000 |      50.0000" >> $c/summa_inputs/localParamInfo.txt
X=""; for v in $(sed -n 's/^X="".*in \(.*\)\\$/\1/p; s/^  \(scalar.*\)\\$/\1/p; s/^  \(scalar.*\); do X=.*/\1/p' ../scratch/2026-12-22/rerun_picks.sh) scalarStreamSnowCover scalarStreamSnowHeat scalarStreamBankMelt scalarStreamRunoff; do X="$X --extra $v"; done
T=${T:-bank$w}
caffeinate -ims python rerun_trials.py $c $r $n $X $([ "$w" = - ] || echo --set streamSnowWidth=$w) --label $T --ranks 2 "$@" < /dev/null > $L/${c}_$T.log 2>&1; echo "$c $T exit $?"; tail -2 $L/${c}_$T.log
