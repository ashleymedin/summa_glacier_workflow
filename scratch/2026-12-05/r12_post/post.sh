#!/bin/bash
# Round 12 post-processing as round 10b's (scratch/2026-11-26/r10b/post.sh): merged two-seed fronts, picks, reruns, glen factor,
# aligned runs and glacier change for the four paper cases, one case at a time beside the Slate and Lemon searches.
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12 OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
for c in wolverine_added_10b gulkana_added_10b wolverine_general gulkana_general; do
  python ../scratch/2026-11-23/r8/post_merge.py $c 2026-12-04r12 calibration_r12 calibration_r12_s43 --skip-evaluate > logs/2026-12-04r12/post_driver_$c.log 2>&1 < /dev/null
  echo "$c post $? $(date)"
done
echo "r12 post done $(date)"
