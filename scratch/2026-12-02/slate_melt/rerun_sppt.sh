#!/bin/bash
# mc_added_fc trial 121 with Apr 1 - Jun 15 precipitation halved (sensitivity: spring snowfall)
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
X="--extra scalarGroundAbsorbedSolar --extra scalarLWNetGround --extra scalarSenHeatGround --extra scalarLatHeatGround --extra scalarSnowAlbedo --extra airtemp"
for v in ${V:-sppt0.5}; do
  ~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_short mc_added_fc ${T:-121} $X --aligned --targets discharge,stream_temperature,snotel_swe,modis_sca \
    --forcing ../scratch/2026-12-02/slate_melt/forcing_$v ${SET} --label $v${LAB} > ../scratch/2026-12-02/slate_melt/rerun_$v${LAB}.log 2>&1 &
done
wait
