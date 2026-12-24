#!/bin/bash
# Round 17's balanced Gulkana picks with soil output, from the case's spun-up ground (ctl) and from the permafrost map's (map; in_added, in_general)
cd "$(dirname "$0")/../../../runs"; export S=$PWD/../scratch/2026-12-24/gulkana_ground
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r17 OMPI_MCA_mpi_yield_when_idle=1 OMP_NUM_THREADS=1
one() {  # case name sample setup label
  X=(); for v in scalarTotalSoilIce scalarTotalSoilLiq scalarSoilDrainage scalarSurfaceRunoff scalarAquiferBaseflow scalarTotalET scalarRainPlusMelt scalarSnowDepth; do X+=(--extra "$v"); done
  T=$S/in_$4; [ $5 = ctl ] && { T=$S/in_$4_ctl; rm -rf $T; cp -R $1/summa_inputs $T; }
  grep -q '^mLayerTemp' $T/outputControl.txt || printf '\nmLayerTemp | 1\nmLayerVolFracIce | 1\n' >> $T/outputControl.txt
  nice -n 10 caffeinate -ims python rerun_trials.py $1 $2 $3 --label $5 --inputs $T "${X[@]}" --ranks 2 < /dev/null > $S/logs/$4_$5.log 2>&1; echo "$(date +%H:%M) $4 $5 exit $?"
}
export -f one
xargs -P 2 -L 1 bash -c 'one "$@"' _ <<J
gulkana_added_10b calibration_r17_s43 414 added map
gulkana_general calibration_r17 381 general map
gulkana_added_10b calibration_r17_s43 414 added ctl
gulkana_general calibration_r17 381 general ctl
J
