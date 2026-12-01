#!/bin/bash
# general trial 465 tied (fan snowfall 4.78) on SUMMA branch grounded-cover, against sample_465_fan_tied: the tied fan builds 3.5 m of white ice
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_grounded OMPI_MCA_mpi_yield_when_idle=1
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarLakeIceThick scalarWetlandFullArea scalarLakeWhiteIceThick; do X="$X --extra $v"; done
python rerun_trials.py gulkana_general_stream calibration_s43 465 $X --aligned --label fan_tied_grounded
