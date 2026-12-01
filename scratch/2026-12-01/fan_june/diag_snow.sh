#!/bin/bash
# trial 440 on gulkana_stream's inputs from before the grow rebuild (a copy, $1), with the fan's snow, ice and melt pond in the daily output:
# why the fan stays at freezing under 2-3 mm of SWE from late May to mid-June 2006
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarWetlandFullArea scalarLakeIceThick scalarLakeWhiteIceThick scalarSfcMeltPond scalarSnowDepth scalarLakeLiqDepth scalarSnowDrainage scalarGroundNetNrgFlux scalarNetRadiation; do X="$X --extra $v"; done
python rerun_trials.py gulkana_stream calibration_final 440 $X --label diag_snow --inputs "$1"
