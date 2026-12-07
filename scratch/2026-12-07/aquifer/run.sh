#!/bin/bash
# Wolverine added-data stream search with the aquifer freed: round 12's trial 457 pinned but for the stream parameters and
# aquiferBaseflowRate/Exp, on discharge, water temperature and mass balance (the warm winter water of stream_r12 is 457's slow aquifer);
# then its evaluation and the balanced trial's rerun, on summa_r12.
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12
caffeinate -ims -w $$ & disown
L=../scratch/2026-12-07/aquifer
step() { n=$1; shift; echo "$(date '+%m-%d %H:%M') $n"; "$@" < /dev/null > $L/$n.log 2>&1 && echo "$(date '+%m-%d %H:%M') $n done" || { echo "$(date '+%m-%d %H:%M') $n failed"; exit 1; }; }
step search python calibrate.py calibrate wolverine_stream_delta --search stream --population 16 --generations 10 --ranks 4 \
  --pin-trial pin_r12:457 --free aquiferBaseflowRate aquiferBaseflowExp --name stream_r12aq
step evaluate python calibrate.py evaluate wolverine_stream_delta --name stream_r12aq --ranks 2 --jobs 2
echo "done $(date)"
