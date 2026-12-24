#!/bin/bash
# Does upland snow thaw Matanuska's mapped permafrost: five years at three snowfall factors, and a test year of the stream case: snow.sh
cd "$(dirname "$0")"; export PATH=$HOME/miniconda3/envs/glacier/bin:$PATH OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa
caffeinate -ims -w $$ & disown
for k in 1 0.5 0.25; do nice -n 10 python snow.py matanuska_general_valley $k 2004-10-01 2009-09-30 x$k & p+=($!); done
nice -n 10 python snow.py matanuska_general_stream_valley 1 2004-10-01 2005-09-30 stream & p+=($!)
wait "${p[@]}"
