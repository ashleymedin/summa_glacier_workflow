#!/bin/bash
# a search's front trials rerun with every target scored, soil and stream heat written: rerun_best.sh <case> <search> <sample>...
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_layerk OMPI_MCA_mpi_yield_when_idle=1
C=$1; N=$2; shift 2
caffeinate -ims -w $$ & disown
~/miniconda3/envs/glacier/bin/python rerun_trials.py $C $N "$@" --jobs 2 --aligned \
  --targets discharge,stream_temperature,snotel_swe,modis_sca --extra scalarSoilBaseflow --extra scalarSurfaceRunoff --extra mLayerTemp \
  --extra mLayerVolFracLiq --extra mLayerVolFracIce --extra scalarStreamLatInflowTemp --extra scalarStreamTemp --extra scalarStreamLatInflow --extra airtemp
