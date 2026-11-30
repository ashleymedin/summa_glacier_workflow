#!/bin/bash
# Gulkana's flow-scaled fan for Fig 3: the fan inputs with the wetlandMaxArea and wetlandFlatArea lines, which build_cases.py
# leaves out of a fixed-area wetland, so rerun_trials.py --set can reach them.
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r10 OMPI_MCA_mpi_yield_when_idle=1
I=gulkana_stream_fan/summa_inputs_lines; rm -rf $I; cp -R gulkana_stream_fan/summa_inputs $I
sed -i '' '/^wetlandPoolCooling /a\
wetlandMaxArea            |       0.0000 |       0.0000 | 1000000000.0000\
wetlandFlatArea           |       0.0000 |       0.0000 | 10000000.0000
' $I/localParamInfo.txt
python rerun_trials.py gulkana_stream calibration_final 440 --extra scalarStreamTemp --extra scalarStreamOutflow --extra scalarStreamLatInflow \
  --inputs $I --set wetlandMaxArea=40000 --set wetlandFlatArea=53000 --label scale < /dev/null > logs/2026-11-30/stream_final/g_scale.log 2>&1 || echo "g_scale failed"
