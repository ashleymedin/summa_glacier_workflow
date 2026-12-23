#!/bin/bash
# One rerun with the ground heat budget as daily output, WY2006-15: run.sh slate|salcha LABEL [rerun_trials.py options]. Slate = slate_added r16_s43 477; Salcha = 427 with the slow aquifer, rain 1, snowfall 1.65.
cd "$(dirname "$0")/../../../runs"; L=$(cd ../scratch/2026-12-24/ground && pwd); w=$1 l=$2; shift 2
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=${SUMMA_DIR:-$HOME/Research/SummaSundials/summa_breakup} DISCHARGE_METRIC=nse OMPI_MCA_mpi_yield_when_idle=1 OMP_NUM_THREADS=1
# layer variables have no daily mean, so Slate's are hourly (added to a copy of its inputs); scalars are daily means
X=(); for v in scalarGroundNetNrgFlux scalarGroundAbsorbedSolar scalarBelowCanopySolar scalarLWNetGround scalarSenHeatGround scalarLatHeatGround "scalarGroundAdvectiveHeatFlux " scalarCanairTemp scalarTotalSoilIce scalarTotalSoilLiq scalarSoilDrainage scalarSurfaceRunoff scalarAquiferBaseflow scalarTotalET scalarRainPlusMelt scalarLAI scalarGroundSnowFraction; do X+=(--extra "$v"); done
[ $w = salcha ] && X+=(--extra mLayerTemp)
IN=${INPUTS:-slate_added/summa_inputs}
[ $w = salcha ] && IN=${INPUTS:-salcha_general_valley/summa_inputs}
T=$(mktemp -d)/in; cp -R $IN $T; X+=(--inputs $T); [ -n "$THC" ] && sed -i '' -E "s/^(thCondSoil +)[^ ]+/\1$THC/" $T/modelDecisions.txt  # THC = thCondSoil choice
[ -n "$DEEP" ] && sed -i '' -E "s/^(deepTherml +)[^ ]+/\1$DEEP/" $T/modelDecisions.txt  # DEEP = deepTherml choice
if [ $w = slate ]; then printf '\n%s | 1\n' mLayerTemp iLayerConductiveFlux iLayerAdvectiveFlux mLayerVolFracLiq >> $T/outputControl.txt; fi
if [ $w = slate ]; then C="slate_added r16_s43 477"; P=""
else C="salcha_general_valley r16_s43 427"; P="--pin aquiferBaseflowExp=3 --pin aquiferBaseflowRate=3.88e-6 --pin frozenPrecipMultip@upland=1.65 --pin liquidPrecipMultip=1"; export SWE_METRIC=corr; fi
nice -n 5 caffeinate -ims python rerun_trials.py $C --calibration-years --label $l $P "${X[@]}" "$@" < /dev/null > $L/${w}_$l.log 2>&1; tail -1 $L/${w}_$l.log
