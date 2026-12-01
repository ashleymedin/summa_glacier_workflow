#!/bin/bash
# paper-1 balanced trials on multi-calib 24bb49b9 (summa_slate), as built (base) and with the canopy fix (canopy)
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python; L=../scratch/2026-12-01/canopy_default; I=$L/inputs
caffeinate -ims -w $$ & disown
go() { $PY rerun_trials.py $1 $2 $3 --aligned --label mc_base > $L/$1_base.log 2>&1 &
       $PY rerun_trials.py $1 $2 $3 --aligned --label mc_canopy --inputs $I/$1 > $L/$1_canopy.log 2>&1 & }
go wolverine_general calibration_s43 454; go wolverine_added_10b calibration_s43 420; wait
go gulkana_added_10b calibration 440; go gulkana_general calibration_s43 465; wait
