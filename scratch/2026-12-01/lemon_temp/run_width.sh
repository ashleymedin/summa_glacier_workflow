#!/bin/bash
# The wetted-width reach (SUMMA stream-width, summa_width): Wolverine's delta case for two years on it and on multi-calib (b = 0 must match),
# and trial 458 on the five-lake lemon_stream_grus at b = 0.26 and 0.5, Q_ref from the gauge's mean runoff (5.39 m3 s-1 over 32 km2).
D="$(cd "$(dirname "$0")" && pwd)"; cd "$D/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1
SRC=$PWD/wolverine_stream_delta/calibration_final_rerun/sample_420_delta
for b in ref:summa_chain width:summa_width; do
  n=${b%%:*}; exe=$HOME/Research/SummaSundials/${b#*:}/bin/summa_sundials_mizuroute_opt.exe
  w=$D/regress_width/$n; rm -rf $w; mkdir -p $w/output $w/state; cp ${SRC}_settings/coldState.nc $w/state/
  sed -e 's/^end_time .*/end_time   = "2007-09-30 23:00"/' -e 's/^start_date .*/start_date = "2005-10-01"/' -e 's/^end_date .*/end_date   = "2007-09-30"/' \
      -e "s#$SRC/output#$w/output#; s#$SRC/state#$w/state#" $SRC/config.toml > $w/config.toml
  mpirun -np 2 $exe -c $w/config.toml > $w/run.log 2>&1 &
done
export SUMMA_DIR=$HOME/Research/SummaSundials/summa_width
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamInflow scalarLakeIceThick scalarWetlandFullArea averageRoutedRunoffTemp \
  averageRoutedRunoff scalarNetRadiation scalarSenHeatGround scalarLatHeatGround scalarGroundNetNrgFlux scalarSnowDepth scalarStreamDepth scalarStreamVelocity scalarStreamWetFrac; do X="$X --extra $v"; done
for b in 0.26 0.5; do
  I=lemon_stream_grus/summa_inputs_w$b; rm -rf $I; cp -R lemon_stream_grus/summa_inputs $I
  printf "%-26s| %12s | %12s | %12s\n" streamWidthExp $b 0.0 0.6 streamRefRunoff 1.684e-07 1.0e-09 1.0e-06 >> $I/basinParamInfo.txt
  python rerun_trials.py lemon_stream_grus calibration_snow 458 $X --inputs $I --label w$b < /dev/null > logs/2026-12-01/lemon_temp/w$b.log 2>&1 &
done
wait; echo done
