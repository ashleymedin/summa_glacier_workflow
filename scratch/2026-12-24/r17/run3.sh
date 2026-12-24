#!/bin/bash
# The rest of round 17 on the laptop, after run2.sh was stopped: 17 on Lemon general now (summa_r17); every 17t seed 42 on the build folder named in the file ice_ready, with f_impede searched (stream_ice), once that file is here
# and gulk_b.sh (process $1) has ended; then 17 on Lemon added once lemon_ready is here. Each is evaluated, its pick rerun and the tables redone. pause.sh holds it while the computer is away.
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r17
export D=$PWD/../scratch/2026-12-24/r17; export L=$D/logs
say() { echo "$(date '+%a %H:%M') $*"; }
summary() {  # the tables of everything evaluated and rerun so far; one writer at a time
  while ! mkdir $D/.lock 2>/dev/null; do sleep 2; done
  python -W ignore $D/table.py > $D/table.txt 2> $L/table.err
  python -W ignore $D/months.py $(ls -d */calibration_r17*_rerun/sample_*[0-9] */onestage*17t_rerun/sample_*_heat 2>/dev/null) > $D/months.txt 2> $L/months.err
  rmdir $D/.lock
}
one() {  # case seed name search population generations ranks options
  c=$1 s=$2 n=$3 q=$4 p=$5 g=$6 r=$7; shift 7
  nice -n 5 python calibrate.py calibrate $c --search $q --population $p --generations $g --ranks $r --seed $s --name $n "$@" < /dev/null > $L/cal_${c}_$n.log 2>&1
  x=$?; say "$c $n calibration exit $x"; [ $x = 0 ] || return
  t=$(python -W ignore -c "import netCDF4 as n,glob; print(' '.join(s.strip() for s in n.Dataset(glob.glob('$c/$n/output/*_calibration.nc')[0])['objective'].target.split(',')))" | sed 's/wgms_amce_0[0-9]*/wgms_gru/g' | tr ' ' '\n' | awk '!a[$0]++' | xargs)
  nice -n 5 python calibrate.py evaluate $c --name $n --targets $t --ranks 2 --jobs 5 < /dev/null > $L/eval_${c}_$n.log 2>&1
  say "$c $n evaluation exit $? ($t)"
  X=""; [ $q = stream_ice ] && { for v in scalarStreamTemp scalarStreamInflow scalarStreamInflowTemp scalarStreamLatInflow scalarStreamLatInflowTemp scalarStreamOutflow scalarStreamDepth \
    scalarStreamWetFrac scalarStreamFrictionHeat scalarStreamSfcInflow scalarStreamSfcInflowTemp scalarHypTemp scalarLakeLiqDepth scalarLakeIceThick scalarAquiferTemp scalarAquiferBaseflow \
    scalarAquiferRecharge scalarGroundAbsorbedSolar scalarLWNetGround scalarSenHeatGround scalarLatHeatGround scalarSurfaceTemp scalarSnowDepth; do X="$X --extra $v"; done; X="$X --label heat"; }
  b=$(python -W ignore -c "import post_merge as p; print(p.merged_picks('$c',['$n'])[0]['balanced'][1])")
  nice -n 5 python rerun_trials.py $c $n $b $X --ranks 2 < /dev/null > $L/rerun_${c}_$n.log 2>&1
  say "$c $n rerun of $b exit $?"; summary
}
export -f say summary one
say "run3 start"
xargs -P 2 -L 1 bash -c 'one "$@"' _ <<J
lemon_general_grus 42 calibration_r17 domain 32 15 4 --targets discharge wgms_amce
lemon_general_grus 43 calibration_r17_s43 domain 32 15 4 --targets discharge wgms_amce
J
while kill -0 $1 2>/dev/null || [ ! -e $D/ice_ready ]; do sleep 30; done
say "17t start"
W=USGS_15236900_daily_flow_to2015.nc G=USGS_15478040_daily_flow_to2015.nc
SUMMA_DIR=$(cat $D/ice_ready) xargs -P 2 -L 1 bash -c 'one "$@"' _ <<J
wolverine_delta_trib 42 onestage_17t stream_ice 60 20 6 --obs flow=$W mb=wolverine_mass_balance_seasonal_to2015.nc
wolverine_general_trib 42 onestage_17t stream_ice 60 20 6 --obs flow=$W wgms_amce=wolverine_wgms_amce_to2015.nc
gulkana_stream 42 onestage_17t stream_ice 60 20 6 --obs flow=$G mb=gulkana_mass_balance_seasonal_to2015.nc
gulkana_general_stream 42 onestage_17t stream_ice 60 20 6 --obs flow=$G wgms_amce=gulkana_wgms_amce_to2015.nc
J
while [ ! -e $D/lemon_ready ]; do sleep 30; done
xargs -P 2 -L 1 bash -c 'one "$@"' _ <<J
lemon_grus_snow 42 calibration_r17 domain 32 15 6 --targets discharge mass_balance wgms_gru
lemon_grus_snow 43 calibration_r17_s43 domain 32 15 6 --targets discharge mass_balance wgms_gru
J
say "round 17 done"
