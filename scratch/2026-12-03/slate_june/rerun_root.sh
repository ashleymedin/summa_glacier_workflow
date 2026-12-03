#!/bin/bash
# org_ir trial 113 with infiltration diagnostics: rootingDepth 2 m (pfinf), 1.0, 0.75, 0.5 and 0.25 m; those runs were on the old frozen area (before multi-calib e31b393a), which this build no longer has
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
S=$PWD/../scratch/2026-12-03/stream_shade
X="--aligned --targets discharge,stream_temperature,snotel_swe,modis_sca"
for v in scalarStreamLatInflowTemp scalarStreamTemp scalarStreamLatInflow airtemp scalarStreamOutflow scalarStreamInflow scalarStreamInflowTemp \
  scalarSoilBaseflow scalarSurfaceRunoff scalarSnowDrainage scalarSoilDrainage scalarAquiferRecharge scalarAquiferBaseflow scalarInfiltration \
  scalarExfiltration scalarRainPlusMelt scalarThroughfallRain scalarCanopyLiqDrainage scalarAquiferTemp scalarSnowDepth \
  scalarFrozenArea scalarInfilArea scalarSaturatedArea scalarMaxInfilRate scalarTotalSoilIce \
  mLayerTemp mLayerVolFracLiq mLayerVolFracIce mLayerDepth mLayerBaseflow; do X="$X --extra $v"; done
P=~/miniconda3/envs/glacier/bin/python
$P rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $S/inputs_pf --label pfinf &
$P rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $S/inputs_pf --label pfr100 --set rootingDepth=1.0 &
$P rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $S/inputs_pf --label pfr75 --set rootingDepth=0.75 &
$P rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $S/inputs_pf --label pfr50 --set rootingDepth=0.5 &
$P rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $S/inputs_pf --label pfr25 --set rootingDepth=0.25 &
wait
