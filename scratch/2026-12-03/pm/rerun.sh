#!/bin/bash
# Daily reruns of each pair's balanced trial (compare.py): parents on summa_r11, <case>_pm on summa_lemon, two at a time.
# Args: case:trial pairs, e.g. wolverine_general:475 wolverine_general_pm:466
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1
PY=/Users/amedin/miniconda3/envs/glacier/bin/python; L=logs/2026-12-03pm; S=$HOME/Research/SummaSundials
go() { c=${1%:*}; t=${1#*:}; case $c in *_pm) b=summa_lemon;; *) b=summa_r11;; esac
  SUMMA_DIR=$S/$b nice -n 5 $PY rerun_trials.py $c calibration_r11 $t --aligned < /dev/null > $L/rerun_${c}_$t.log 2>&1; echo "$c $t done ($?) $(date)"; }
set -- "$@"
while [ $# -gt 0 ]; do go $1 & [ -n "$2" ] && go $2 & wait; shift 2; done
echo "reruns done $(date)"
