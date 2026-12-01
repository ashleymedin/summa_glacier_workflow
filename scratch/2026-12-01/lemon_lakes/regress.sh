#!/bin/bash
# Two years of the Wolverine delta rerun (one head feeding the lake) on the reference and the wetland-chain binaries; outputs should match.
cd "$(dirname "$0")"
export OMPI_MCA_mpi_yield_when_idle=1
SRC=../../../runs/wolverine_stream_delta/calibration_final_rerun/sample_420_delta
for b in ref:summa_lemonstream chain:summa_chain; do
  n=${b%%:*}; exe=$HOME/Research/SummaSundials/${b#*:}/bin/summa_sundials_mizuroute_opt.exe
  w=$PWD/regress/$n; rm -rf $w; mkdir -p $w/output $w/state
  cp $SRC/../sample_420_delta_settings/coldState.nc $w/state/
  sed -e 's/^end_time .*/end_time   = "2007-09-30 23:00"/' -e 's/^start_date .*/start_date = "2005-10-01"/' -e 's/^end_date .*/end_date   = "2007-09-30"/' \
      -e "s#$(cd $SRC && pwd)/output#$w/output#; s#$(cd $SRC && pwd)/state#$w/state#" $SRC/config.toml > $w/config.toml
  mpirun -np 2 $exe -c $w/config.toml > $w/run.log 2>&1 &
done
wait
