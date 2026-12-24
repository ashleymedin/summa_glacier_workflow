#!/bin/bash
# Slate's four stream cases spun up on summa_r17f, their permafrost HRUs' soil from the maps (runs/spinup.py). Waits for process $1.
cd "$(dirname "$0")/../../../runs"; export L=$PWD/../scratch/2026-12-24/r17f/logs
while kill -0 $1 2>/dev/null; do sleep 10; done
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r17f OMP_NUM_THREADS=1
printf '%s\n' slate_added_stream slate_general_stream slate_added_stream_valley slate_general_stream_valley | xargs -P 2 -I{} bash -c 'nice -n 10 caffeinate -ims python spinup.py {} > $L/spin_{}.log 2>&1 < /dev/null; echo "{} exit $?"'
