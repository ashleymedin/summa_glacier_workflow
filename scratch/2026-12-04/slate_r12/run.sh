#!/bin/bash
# slate_stream_org_pfwd round 12 on summa_r12, searched as mc_pfwd was (16 x 10, discharge + SWE), now over the case's
# WY2006-15 with evaluation to Jul 2026, from the permafrost maps' start (no spin-up, which would thaw it); waits for round 12 (pid $1)
# and for the forcing to 2026-07 (slate_extend/ready).
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12 OMPI_MCA_mpi_yield_when_idle=1
PY=/Users/amedin/miniconda3/envs/glacier/bin/python; L=../scratch/2026-12-04/slate_r12
[ -n "$1" ] && while kill -0 $1 2>/dev/null; do sleep 120; done
until [ -e ../scratch/2026-12-04/slate_extend/ready ]; do sleep 120; done
caffeinate -ims -w $$ & disown
echo "round 12 finished and forcing ready, searching $(date)"
$PY calibrate.py calibrate slate_stream_org_pfwd --search domain --population 16 --generations 10 --ranks 4 --seed 42 \
  --name calibration_r12 --targets discharge snotel_swe < /dev/null > $L/search.log 2>&1 || { echo "search exited $?"; exit 1; }
$PY calibrate.py evaluate slate_stream_org_pfwd --name calibration_r12 --ranks 2 --jobs 2 --targets discharge snotel_swe \
  < /dev/null > $L/evaluate.log 2>&1 || echo "evaluation exited $?"
echo "slate round 12 done $(date)"
