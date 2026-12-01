#!/bin/bash
# lemon_stream_grus on lemon_grus_snow (trial 458, the Hugonnet calibration, until the WGMS recalibration lands), each GRU's reach growing
# with its glacier (reach_dist.py --grus), gwTemp airTemp, on SUMMA under-ice 68728d52; the same trial with no reach growth beside it.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_lemonstream OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/runs/logs/2026-12-01/lemon_stream; mkdir -p $L; cd runs
step() { n=$1; shift; echo "$(date +%H:%M) $n"; "$@" < /dev/null > $L/$n.log 2>&1 || echo "$n failed"; }
[ -e lemon_stream_grus/calibration_snow ] || ln -s ../lemon_grus_snow/calibration lemon_stream_grus/calibration_snow
step spinup python spinup.py lemon_stream_grus
I=lemon_stream_grus/summa_inputs_nogrow; rm -rf $I; cp -R lemon_stream_grus/summa_inputs $I
python -c "import netCDF4 as n; a=n.Dataset('$I/attributes.nc','a'); a['reachDist'][:]=0; a.close()"
X="--extra scalarStreamTemp --extra scalarStreamOutflow --extra scalarStreamLatInflow --extra scalarLakeIceThick --extra scalarWetlandFullArea"
step grow python rerun_trials.py lemon_stream_grus calibration_snow 458 $X --label grow &
step nogrow python rerun_trials.py lemon_stream_grus calibration_snow 458 $X --inputs $I --label nogrow &
wait; echo "$(date +%H:%M) done"
