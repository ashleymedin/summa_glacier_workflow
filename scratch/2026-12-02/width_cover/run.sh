#!/bin/bash
# SUMMA width-cover (summa_width): the reach keeps its full width under snow or ice. Wolverine 420, Gulkana 440 and Lemon 458 at their gauges' b.
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_width OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/logs/2026-12-02/width_cover; mkdir -p $L
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamInflow scalarStreamDepth scalarStreamWetFrac scalarStreamFrictionHeat scalarNetRadiation scalarWetlandFullArea scalarLakeIceThick; do X="$X --extra $v"; done
python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --inputs wolverine_stream_delta/summa_inputs_wb0.36 --label wc < /dev/null > $L/wolverine.log 2>&1 &
python rerun_trials.py gulkana_stream calibration_final 440 $X --inputs gulkana_stream/summa_inputs_wb0.32 --label wc < /dev/null > $L/gulkana.log 2>&1 &
python rerun_trials.py lemon_stream_grus calibration_snow 458 $X --label wc < /dev/null > $L/lemon.log 2>&1 &
wait; echo "$(date +%H:%M) done"
