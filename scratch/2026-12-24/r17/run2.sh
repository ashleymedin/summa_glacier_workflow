#!/bin/bash
# Takes over run.sh's queue once its running searches (xargs, process $1) end: 17's picks and reruns; then 17t seed 42 on Wolverine, 17t seed 42 on Gulkana and 17 on Lemon,
# each search evaluated as it ends, then its pick rerun daily with the heat terms, and table.txt (parameters, scores) and months.txt (seasonal shape, aquifer share) redone.
# Stops itself at STOP. A search cut off there goes on with calibration.resume = its calibration.nc. Second seeds and Lemon 17t are on Anvil (anvil/).
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r17
export D=$PWD/../scratch/2026-12-24/r17; export L=$D/logs
STOP=${STOP:-202612260730} WAIT=$1
caffeinate -ims -w $$ & disown
say() { echo "$(date '+%a %H:%M') $*"; }
tree() { local p; for p in $(pgrep -P $1); do tree $p; echo $p; done; }
(
  while [ "$(date +%Y%m%d%H%M)" -lt $STOP ]; do sleep 30; done
  say "stopping at the deadline"
  me=$(sh -c 'echo $PPID'); own=$( (tree $$; ps -p $WAIT -o command= | grep -q '^xargs' && { tree $WAIT; echo $WAIT; }) | grep -vx "$me"); kill $$ $own 2>/dev/null; sleep 20; kill -9 $own 2>/dev/null
) & disown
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
  X=""; [ $q = stream ] && { for v in scalarStreamTemp scalarStreamInflow scalarStreamInflowTemp scalarStreamLatInflow scalarStreamLatInflowTemp scalarStreamOutflow scalarStreamDepth \
    scalarStreamWetFrac scalarStreamFrictionHeat scalarStreamSfcInflow scalarStreamSfcInflowTemp scalarHypTemp scalarLakeLiqDepth scalarLakeIceThick scalarAquiferTemp scalarAquiferBaseflow \
    scalarAquiferRecharge scalarGroundAbsorbedSolar scalarLWNetGround scalarSenHeatGround scalarLatHeatGround scalarSurfaceTemp scalarSnowDepth; do X="$X --extra $v"; done; X="$X --label heat"; }
  b=$(python -W ignore -c "import post_merge as p; print(p.merged_picks('$c',['$n'])[0]['balanced'][1])")
  nice -n 5 python rerun_trials.py $c $n $b $X --ranks 2 < /dev/null > $L/rerun_${c}_$n.log 2>&1
  say "$c $n rerun of $b exit $?"; summary
}
export -f say summary one
say "run2 waits for $WAIT, stops at $STOP"
while ps -p $WAIT -o command= | grep -q '^xargs'; do sleep 10; done
say "17 searches done"
mkdir -p logs/2026-12-24r17
printf "%s\n" wolverine_added_10b wolverine_general gulkana_added_10b gulkana_general | xargs -P 4 -I{} bash -c \
  'nice -n 5 python post_merge.py {} 2026-12-24r17 calibration_r17 calibration_r17_s43 --skip-evaluate > logs/2026-12-24r17/post_driver_{}.log 2>&1 < /dev/null; say "{} post exit $?"'
summary
W=USGS_15236900_daily_flow_to2015.nc G=USGS_15478040_daily_flow_to2015.nc
xargs -P 2 -L 1 bash -c 'one "$@"' _ <<J
wolverine_delta_trib 42 onestage_17t stream 60 20 6 --obs flow=$W mb=wolverine_mass_balance_seasonal_to2015.nc
wolverine_general_trib 42 onestage_17t stream 60 20 6 --obs flow=$W wgms_amce=wolverine_wgms_amce_to2015.nc
gulkana_stream 42 onestage_17t stream 60 20 6 --obs flow=$G mb=gulkana_mass_balance_seasonal_to2015.nc
gulkana_general_stream 42 onestage_17t stream 60 20 6 --obs flow=$G wgms_amce=gulkana_wgms_amce_to2015.nc
lemon_grus_snow 42 calibration_r17 domain 32 15 6 --targets discharge mass_balance wgms_gru
lemon_general_grus 42 calibration_r17 domain 32 15 6 --targets discharge wgms_amce
lemon_grus_snow 43 calibration_r17_s43 domain 32 15 6 --targets discharge mass_balance wgms_gru
lemon_general_grus 43 calibration_r17_s43 domain 32 15 6 --targets discharge wgms_amce
J
say "round 17 done"
