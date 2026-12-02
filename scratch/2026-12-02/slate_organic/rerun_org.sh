#!/bin/bash
# mc_kfix trials rerun on an organic-mat input folder: rerun_org.sh <inputs dir> <label> <sample>...
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=${SUMMA_DIR:-~/Research/SummaSundials/summa_slate} OMPI_MCA_mpi_yield_when_idle=1
I=$(cd ../scratch/2026-12-02/slate_organic && realpath "$1"); L=$2; shift 2
caffeinate -ims -w $$ & disown
~/miniconda3/envs/glacier/bin/python rerun_trials.py slate_stream_kfix mc_kfix "$@" --inputs $I --ranks 2 --label $L --aligned \
  --targets discharge,stream_temperature,snotel_swe,modis_sca --extra scalarSoilBaseflow --extra scalarSurfaceRunoff --extra mLayerTemp --extra mLayerVolFracLiq
