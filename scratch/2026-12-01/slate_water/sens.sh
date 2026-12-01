#!/bin/bash
# slate added-data trial 35, one change at a time to the summer water: less ET (rooting depth, stomatal resistance), more infiltration (ice impedance)
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_slate OMPI_MCA_mpi_yield_when_idle=1
PY=~/miniconda3/envs/glacier/bin/python; L=../scratch/2026-12-01/slate_water
E="--extra scalarTotalET --extra scalarTotalRunoff --extra scalarSurfaceRunoff --extra scalarSoilBaseflow --extra scalarTotalSoilWat --extra scalarTotalSoilIce --extra scalarStreamLatInflowTemp --extra scalarStreamLatInflow --extra scalarStreamTemp --extra airtemp"
go() { label=$1; shift; $PY rerun_trials.py slate_stream_short mc_added 35 --label $label $E "$@" > $L/sens_$label.log 2>&1 & }
if [ -z "$1" ]; then
go root05 --set rootingDepth=0.5
go stom100 --set minStomatalResistance=100
go impede05 --set f_impede=0.5
go all3 --set rootingDepth=0.5 --set minStomatalResistance=100 --set f_impede=0.5
wait
fi
# interception: canopy evaporation of intercepted rain is 50-80% of July rain on ERA5's daily drizzle
if [ "$1" = intercept ]; then
  go rcap02 --set refInterceptCapRain=0.2
  go tf09 --set throughfallScaleRain=0.9
  go rcap02tf09 --set refInterceptCapRain=0.2 --set throughfallScaleRain=0.9
  wait
fi
