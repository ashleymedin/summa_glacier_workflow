#!/bin/bash
# the round-10 general trials (no stream domains) on multi-calib 4b7e6a3b (base) and area-conserve 47d780c7 (area)
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/logs/2026-12-03/area_conserve; mkdir -p $L; S=$HOME/Research/SummaSundials
r() { lab=$1; dir=$2; shift 2; SUMMA_DIR=$S/$dir python rerun_trials.py "$@" --aligned --label $lab < /dev/null > $L/${1}_$lab.log 2>&1; echo "$(date +%H:%M) $1 $lab $?"; }
for v in "base summa" "area summa_areadbg"; do set -- $v
  r $1 $2 wolverine_general calibration_s43 454 &
  r $1 $2 gulkana_general calibration_s43 465 &
done
wait; echo "$(date +%H:%M) done"
