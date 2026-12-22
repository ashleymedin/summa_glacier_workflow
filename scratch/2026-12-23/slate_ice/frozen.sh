#!/bin/bash
# Slate's 16t pick from the permafrost maps' start instead of the spun-up, thawed one: frozen.sh
cd "$(dirname "$0")/../../../runs"; L=$(cd ../scratch/2026-12-23/slate_ice && pwd)
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r16t
X="--extra scalarTotalSoilIce --extra scalarTotalSoilLiq --extra scalarAquiferRecharge --extra scalarAquiferBaseflow"
while pgrep -f "sample_[0-9]*_rule/config.toml" > /dev/null; do sleep 15; done
python rerun_trials.py slate_added_stream onestage 1125 $X --inputs $L/inputs_frozen --label frozen --ranks 2 < /dev/null > $L/frozen.log 2>&1; echo "frozen exit $?"; tail -3 $L/frozen.log
