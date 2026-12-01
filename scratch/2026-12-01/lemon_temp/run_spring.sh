#!/bin/bash
# Trial 458 on the five-lake lemon_stream_grus with the outputs of a spring heat budget: each GRU's routed runoff temperature, and each
# reach column's energy balance, snow, depth and velocity.
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_chain OMPI_MCA_mpi_yield_when_idle=1
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamInflow scalarStreamSfcInflow scalarLakeIceThick scalarWetlandFullArea \
  averageRoutedRunoffTemp averageRoutedRunoff scalarNetRadiation scalarSenHeatGround scalarLatHeatGround scalarGroundNetNrgFlux scalarSnowDepth \
  scalarStreamDepth scalarStreamVelocity scalarSurfaceRunoff scalarAquiferBaseflow scalarSurfaceTemp scalarAirTempWindow scalarAirTempAnnual; do X="$X --extra $v"; done
python rerun_trials.py lemon_stream_grus calibration_snow 458 $X --label spring < /dev/null > logs/2026-12-01/lemon_temp/spring.log 2>&1
grep -h failed lemon_stream_grus/calibration_snow_rerun/sample_458_spring/run.log
