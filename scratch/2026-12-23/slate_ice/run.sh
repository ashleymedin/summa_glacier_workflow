#!/bin/bash
# Slate's 16t pick and round-15 trial 329 again with the soil's ice, drainage and aquifer recharge, to see whether thawing ground feeds the aquifer: run.sh
cd "$(dirname "$0")/../../../runs"; L=$(cd ../scratch/2026-12-23/slate_ice && pwd)
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r16t
X="--extra scalarTotalSoilIce --extra scalarTotalSoilLiq --extra scalarAquiferRecharge --extra scalarAquiferBaseflow --extra scalarSoilDrainage --extra mLayerTemp --extra mLayerVolFracIce"
caffeinate -ims python rerun_trials.py slate_added_stream onestage 1125 $X --label ice --ranks 2 < /dev/null > $L/1125.log 2>&1 &
python rerun_trials.py slate_added_stream calibration_r15 329 $X --label ice --ranks 2 < /dev/null > $L/329.log 2>&1 &
wait
