#!/bin/bash
# Slate on summa_r13 (overflow in) scoring discharge, water temperature and SNOTEL SWE (the case's targets), 16 x 10 seed 42;
# waits for the Wolverine stream search to finish so it has the cores.
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r13 OMPI_MCA_mpi_yield_when_idle=1
L=../scratch/2026-12-07/slate_fig
while pgrep -f "calibrate.py calibrate wolverine_stream_delta" > /dev/null; do sleep 120; done
caffeinate -ims -w $$ & disown
echo "searching $(date)"
python calibrate.py calibrate slate_stream_org_pfwd --search domain --population 16 --generations 10 --ranks 4 --seed 42 \
  --name calibration_r13 < /dev/null > $L/search_r13.log 2>&1 || { echo "search exited $? $(date)"; exit 1; }
echo "search done $(date)"
python calibrate.py evaluate slate_stream_org_pfwd --name calibration_r13 --ranks 2 --jobs 2 < /dev/null > $L/evaluate_r13.log 2>&1 || echo "evaluation exited $?"
echo "slate r13 done $(date)"
