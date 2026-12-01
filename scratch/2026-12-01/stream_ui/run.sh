#!/bin/bash
# Stream search on Wolverine's delta case, pinned to trial 420 of wolverine_added_10b s43, on multi-calib 8b9070dc (reach water at
# freezing under ice or snow) with gwTemp airTemp, the lake and reach on the upland's snowfall multiplier: wetlandPoolCooling and
# C_ATGW free; 12 x 8 as stream_cheap_r9
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/logs/2026-12-01/stream_ui; mkdir -p $L
echo "$(date +%H:%M) stream_ui"
python calibrate.py calibrate wolverine_stream_delta --search stream --population 12 --generations 8 --ranks 3 --pin-trial calibration_final:420 --name stream_ui < /dev/null > $L/stream_ui.log 2>&1 || echo failed
echo "$(date +%H:%M) done"
