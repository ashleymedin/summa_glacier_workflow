#!/bin/bash
# Trial 420's delta case with the valley floor's wetlandFlatArea (flat_area.py): the delta and the lake spread over it above their outlets.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_reach OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/runs/logs/2026-12-01/flat_area; mkdir -p $L; cd runs
S=$PWD/../scratch/2026-12-01/flat_area; rm -rf $S/inputs_delta; cp -R wolverine_stream_delta/summa_inputs $S/inputs_delta
sed -i '' '/^wetlandShape /a\
wetlandFlatArea           |       0.0000 |       0.0000 |   1.0000e+07
' $S/inputs_delta/localParamInfo.txt
X="--extra scalarStreamTemp --extra scalarStreamOutflow --extra scalarStreamLatInflow"
echo "$(date +%H:%M) delta_flat"
python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --inputs $S/inputs_delta --set wetlandFlatArea=9100 --label delta_flat < /dev/null > $L/delta_flat.log 2>&1 || echo failed
echo "$(date +%H:%M) done"
