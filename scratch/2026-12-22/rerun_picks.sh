#!/bin/bash
# Reruns the balanced pick of each finished 16t search over the whole record, with the reach and open-water heat terms as daily means (label heat).
#   ./rerun_picks.sh [case ...]
cd "$(dirname "$0")/../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r16t
L=$(cd ../scratch/2026-12-22 && pwd)
X=""; for v in scalarStreamTemp scalarStreamInflow scalarStreamInflowTemp scalarStreamLatInflow scalarStreamLatInflowTemp scalarStreamOutflow scalarStreamDepth \
  scalarStreamWetFrac scalarStreamFrictionHeat scalarStreamSfcInflow scalarStreamSfcInflowTemp scalarHypTemp scalarLakeLiqDepth scalarLakeIceThick scalarAquiferTemp scalarAquiferBaseflow \
  scalarAquiferRecharge scalarGroundAbsorbedSolar scalarLWNetGround scalarSenHeatGround scalarLatHeatGround scalarSurfaceTemp scalarSnowDepth; do X="$X --extra $v"; done
[ $# -gt 0 ] || set -- wolverine_stream_delta wolverine_general_stream gulkana_stream gulkana_general_stream lemon_stream_grus lemon_general_stream slate_added_stream slate_general_stream
for c in "$@"; do
  read -r n s <<< "$(python -W ignore -c "import post_merge as p; b=p.merged_picks('$c',['onestage','onestage_s43'])[0]['balanced']; print(*b)")"
  t0=$(date +%s)
  python rerun_trials.py $c $n $s $X --label heat --ranks 2 < /dev/null > $L/rerun_$c.log 2>&1
  echo "$c $n $s exit $? $(( $(date +%s) - t0 )) s" >> $L/rerun_picks.done
done
