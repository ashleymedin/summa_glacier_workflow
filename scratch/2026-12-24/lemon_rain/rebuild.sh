#!/bin/bash
# After install.py swap: spin up Lemon's added-data cases, then rebuild the tributary case from its parent: rebuild.sh
cd "$(dirname "$0")/../../.."; L=$PWD/scratch/2026-12-24/lemon_rain; export PATH=$HOME/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa
caffeinate -ims -w $$ & disown
cd runs; for c in lemon_grus_snow lemon_stream_grus; do (python spinup.py $c > $L/spinup_$c.log 2>&1; r=$?; echo "$c exit $r"; exit $r) & p+=($!); done; for q in "${p[@]}"; do wait $q || exit 1; done; cd ..
python add_tributary.py runs/lemon_stream_grus runs/lemon_stream_trib --gru 3 --length 1351 --fall 582 --surface 12000 --elevation 604 --ref-runoff 1.692e-07 --gauge usgs:15052000 --gauge-seg 3 > $L/trib.log 2>&1; echo "tributary exit $?"
