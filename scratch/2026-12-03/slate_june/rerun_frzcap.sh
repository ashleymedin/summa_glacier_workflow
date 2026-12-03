#!/bin/bash
# org_ir trial 113 with the frozen area from ice capping the surface (frozen-cap): rootingDepth 2 m (pffc) and 0.5 m (pffc50); upland field capacity 0.13 (pffcfc), and kAnisotropic x5 (pffcfk)
cd "$(dirname "$0")/../../../runs"
export SUMMA_DIR=~/Research/SummaSundials/summa_frzcap_lk  # layer-transmissivity 3722b5eb + d820622c, worktree since removed OMPI_MCA_mpi_yield_when_idle=1
caffeinate -ims -w $$ & disown
S=$PWD/../scratch/2026-12-03/stream_shade
X="--aligned --targets discharge,stream_temperature,snotel_swe,modis_sca"
for v in scalarStreamLatInflowTemp scalarStreamTemp scalarStreamLatInflow airtemp scalarStreamOutflow scalarStreamInflow scalarStreamInflowTemp \
  scalarSoilBaseflow scalarSurfaceRunoff scalarSnowDrainage scalarSoilDrainage scalarAquiferRecharge scalarAquiferBaseflow scalarInfiltration \
  scalarExfiltration scalarRainPlusMelt scalarThroughfallRain scalarCanopyLiqDrainage scalarAquiferTemp scalarSnowDepth \
  scalarFrozenArea scalarInfilArea scalarSaturatedArea scalarMaxInfilRate scalarTotalSoilIce \
  mLayerTemp mLayerVolFracLiq mLayerVolFracIce mLayerDepth mLayerBaseflow; do X="$X --extra $v"; done
P=~/miniconda3/envs/glacier/bin/python
$P rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $S/inputs_pf --label pffc &
$P rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $S/inputs_pf --label pffc50 --set rootingDepth=0.5 &
$P rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $S/inputs_pf --label pffcfc --pin fieldCapacity@upland=0.13 &
$P rerun_trials.py slate_stream_org_ir mc_org_ir 113 $X --inputs $S/inputs_pf --label pffcfk --pin fieldCapacity@upland=0.13 --pin kAnisotropic=75.3 &
wait
