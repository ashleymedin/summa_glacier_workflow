#!/bin/bash
# Wolverine added (420) and Gulkana general (465) stream cases on the area-conserve build (summa_areadbg): area changes move
# snow, soil, canopy and aquifer water with the area and what they still create is owed by the runoff
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_areadbg OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/logs/2026-12-02/areadbg; mkdir -p $L
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarWetlandFullArea scalarLakeIceThick scalarSnowDepth scalarAquiferTemp; do X="$X --extra $v"; done
python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --label ${1:-areafix} < /dev/null > $L/w2.log 2>&1 &
python rerun_trials.py gulkana_general_stream calibration_s43 465 --aligned $X --label ${1:-areafix} < /dev/null > $L/gg2.log 2>&1 &
wait
