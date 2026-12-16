#!/bin/bash
# Round-15 pick 406 of slate_added_stream rerun on the elevation-band HRUs and on the valley floor / upland / alpine HRUs
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r16t
L=$(cd ../scratch/2026-12-17/slate_valley && pwd)
X=""; for v in scalarStreamTemp scalarSnowDepth mLayerTemp; do X="$X --extra $v"; done
python rerun_trials.py slate_added_stream calibration_r15 406 --label bands --ranks 2 $X < /dev/null > $L/rerun_bands.log 2>&1 &
python rerun_trials.py slate_added_stream calibration_r15 406 --label valley --ranks 2 $X --inputs slate_added_stream_valley/summa_inputs \
    --forcing slate_added_stream_valley/forcing < /dev/null > $L/rerun_valley.log 2>&1 &
wait
echo "done $(date)" > $L/rerun.done
