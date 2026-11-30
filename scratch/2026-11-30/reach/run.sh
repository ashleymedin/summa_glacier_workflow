#!/bin/bash
# Trial 420 (lake with fetch roughness) on SUMMA branch reach-length: the reach grows as the modelled glacier leaves its path (reachDist).
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_reach OMPI_MCA_mpi_yield_when_idle=1
S=$PWD/scratch/2026-11-30/reach; L=$PWD/runs/logs/2026-11-30/reach; mkdir -p $L; cd runs
I=$S/inputs; rm -rf $I; cp -R wolverine_stream_lake/summa_inputs $I
python ../reach_dist.py $I/attributes.nc ../domains/wolverine.yaml
X="--extra scalarStreamTemp --extra scalarStreamOutflow --extra scalarStreamLatInflow"
python rerun_trials.py wolverine_stream_delta calibration_final 420 $X --label fetch_reach --inputs $I < /dev/null > $L/fetch_reach.log 2>&1 || echo failed
echo "$(date +%H:%M) done"
