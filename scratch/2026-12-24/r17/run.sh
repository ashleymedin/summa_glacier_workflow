#!/bin/bash
# Round 17, Wolverine and Gulkana, on summa_r17 (multi-calib bc480014): 17 as round 16 (discharge NSE and mass, WY2006-15, 32 x 15, both seeds), post_merge,
# then 17t as round 16t (with water temperature, 60 x 20, hydrology masked after WY2015; Wolverine with its side channels), seed 42 of all four, evaluations, then seed 43.
# Stops itself at STOP. A search cut off there goes on with calibration.resume = its calibration.nc. run.sh from t skips 17.
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r17
export L=$PWD/../scratch/2026-12-24/r17/logs; mkdir -p $L
STOP=${STOP:-202612260730}
caffeinate -ims -w $$ & disown
say() { echo "$(date '+%a %H:%M') $*"; }; export -f say
tree() { local p; for p in $(pgrep -P $1); do tree $p; echo $p; done; }  # this script's own descendants
(
  while [ "$(date +%Y%m%d%H%M)" -lt $STOP ]; do sleep 30; done
  say "stopping at the deadline"
  me=$(sh -c 'echo $PPID'); own=$(tree $$ | grep -vx "$me"); kill $$ $own 2>/dev/null; sleep 20; kill -9 $own 2>/dev/null
) & disown
one() {  # case seed name search population generations ranks options
  c=$1 s=$2 n=$3 q=$4 p=$5 g=$6 r=$7; shift 7
  nice -n 5 python calibrate.py calibrate $c --search $q --population $p --generations $g --ranks $r --seed $s --name $n "$@" < /dev/null > $L/cal_${c}_$n.log 2>&1
  say "$c $n calibration exit $?"
}
ev() {  # case name jobs targets
  c=$1 n=$2 j=$3; shift 3
  nice -n 5 python calibrate.py evaluate $c --name $n --targets "$@" --ranks 2 --jobs $j < /dev/null > $L/eval_${c}_$n.log 2>&1
  say "$c $n evaluation exit $?"
}
both() { one $1 $2 $3 domain 32 15 4 --targets discharge $4; ev $1 $3 3 discharge $4; }
export -f one ev both
say "start, stop at $STOP"
if [ "$1" != t ]; then
  printf "%s\n" "wolverine_added_10b 42 calibration_r17 mass_balance" "wolverine_added_10b 43 calibration_r17_s43 mass_balance" \
    "wolverine_general 42 calibration_r17 wgms_amce" "wolverine_general 43 calibration_r17_s43 wgms_amce" \
    "gulkana_added_10b 42 calibration_r17 mass_balance" "gulkana_added_10b 43 calibration_r17_s43 mass_balance" \
    "gulkana_general 42 calibration_r17 wgms_amce" "gulkana_general 43 calibration_r17_s43 wgms_amce" | xargs -P 3 -L 1 bash -c 'both "$@"' _
  say "17 searches done"
  mkdir -p logs/2026-12-24r17
  printf "%s\n" wolverine_added_10b wolverine_general gulkana_added_10b gulkana_general | xargs -P 4 -I{} bash -c \
    'nice -n 5 python post_merge.py {} 2026-12-24r17 calibration_r17 calibration_r17_s43 --skip-evaluate > logs/2026-12-24r17/post_driver_{}.log 2>&1 < /dev/null; say "{} post exit $?"'
fi
W=USGS_15236900_daily_flow_to2015.nc G=USGS_15478040_daily_flow_to2015.nc
jobs_t() {  # seed name
  cat <<J
wolverine_delta_trib $1 $2 stream 60 20 6 --obs flow=$W mb=wolverine_mass_balance_seasonal_to2015.nc
wolverine_general_trib $1 $2 stream 60 20 6 --obs flow=$W wgms_amce=wolverine_wgms_amce_to2015.nc
gulkana_stream $1 $2 stream 60 20 6 --obs flow=$G mb=gulkana_mass_balance_seasonal_to2015.nc
gulkana_general_stream $1 $2 stream 60 20 6 --obs flow=$G wgms_amce=gulkana_wgms_amce_to2015.nc
J
}
jobs_t 42 onestage_17t | xargs -P 2 -L 1 bash -c 'one "$@"' _
printf "%s\n" "wolverine_delta_trib onestage_17t 5 discharge mass_balance stream_temperature" "wolverine_general_trib onestage_17t 5 discharge wgms_amce stream_temperature" \
  "gulkana_stream onestage_17t 5 discharge mass_balance stream_temperature" "gulkana_general_stream onestage_17t 5 discharge wgms_amce stream_temperature" | xargs -P 2 -L 1 bash -c 'ev "$@"' _
jobs_t 43 onestage_s43_17t | xargs -P 2 -L 1 bash -c 'one "$@"' _
say "round 17 done"
