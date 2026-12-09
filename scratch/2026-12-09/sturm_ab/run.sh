#!/bin/bash
# Snow conductivity A/B: one round-13 seed-42 front trial per glacier case rerun on summa_r14 (multi-calib 13e9ac45 + strm1997)
# with Jordan (jrdn1991) and Sturm et al. 1997 (strm1997), inputs copied from each case with only thCondSnow changed.
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r14
caffeinate -ims -w $$ & disown
S=$PWD/../scratch/2026-12-09/sturm_ab
one() { c=$1 n=$2 o=$3
  python rerun_trials.py $c calibration_r13 $n --inputs $S/$c/$o --label $o --ranks 2 \
    --extra mLayerTemp --extra mLayerHeight --extra scalarSnowDepth > $S/${c}_$o.log 2>&1 && echo "$(date '+%H:%M') $c $o done" || echo "$(date '+%H:%M') $c $o exited $?"
}
export -f one; export S
printf "%s\n" "wolverine_added_10b 425 jrdn1991" "wolverine_added_10b 425 strm1997" "gulkana_added_10b 403 jrdn1991" "gulkana_added_10b 403 strm1997" \
  "wolverine_general 392 jrdn1991" "wolverine_general 392 strm1997" "gulkana_general 417 jrdn1991" "gulkana_general 417 strm1997" \
  | xargs -P 4 -L 1 bash -c 'one $0 $1 $2'
echo "$(date '+%H:%M') A/B done"
