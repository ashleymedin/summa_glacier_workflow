#!/bin/bash
# Picks rerun on branch macropore-ice (ice slows macropore flow too): run.sh < jobs, each line CASE NAME SAMPLE LABEL [rerun_trials options]; label ice (f_impede as in the case) or ice14
cd "$(dirname "$0")/../../../runs"; export S=$PWD/../scratch/2026-12-24/macropore_ice
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=${SUMMA_DIR:-$HOME/Research/SummaSundials/summa_mpice} OMPI_MCA_mpi_yield_when_idle=1 OMP_NUM_THREADS=1
one() {
  c=$1 n=$2 s=$3 l=$4; shift 4
  X=(); for v in scalarTotalSoilIce scalarSoilDrainage scalarSurfaceRunoff scalarAquiferBaseflow scalarRainPlusMelt; do X+=(--extra "$v"); done
  nice -n 10 caffeinate -ims python rerun_trials.py $c $n $s --label $l "$@" "${X[@]}" --ranks 2 < /dev/null > $S/logs/${c}_$l.log 2>&1; echo "$(date +%H:%M) $c $l exit $?"
}
export -f one
xargs -P ${P:-2} -L 1 bash -c 'one "$@"' _
