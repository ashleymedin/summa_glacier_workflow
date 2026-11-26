#!/bin/bash
# Round 9's general fronts rescored on round 10's code (summa_r10): each front member rerun over the calibration years (label c10cal), and
# calibrate.py evaluate for the held-out years (<folder>_evaluation); merge_r9_r10.py then merges them with round 10's fronts.
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r10 OMPI_MCA_mpi_yield_when_idle=1
L=logs/2026-11-26/rescore_r9; mkdir -p $L
front() { python -c "import glob,netCDF4 as nc,numpy as np; d=nc.Dataset(glob.glob('$1/$2/output/*_calibration.nc')[0]); print(*(np.flatnonzero(np.asarray(d['pareto_front'][:])==1)+1))"; }
one() {
  python rerun_trials.py $1 $2 $(front $1 $2) --aligned --calibration-years --label c10cal --jobs 2 --ranks 2 < /dev/null > $L/$1_$2_cal.log 2>&1 || echo "$1 $2 cal failed"
  python calibrate.py evaluate $1 --name $2 --ranks 2 --jobs 2 < /dev/null > $L/$1_$2_eval.log 2>&1 || echo "$1 $2 eval failed"
}
for c in wolverine_general gulkana_general; do for n in calibration_1125r9 calibration_s43_1125r9; do one $c $n & done; done; wait; echo done
