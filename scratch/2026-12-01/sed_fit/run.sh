#!/bin/bash
# Trial 420's lake case with the bed's depth (19.9 m mean, stage shape 0.77, bed_lake.py on the general domain): no sediment, for
# sed_fit.py's global fit; then with the fitted sediment (FIT="conc settle" as arguments).
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_reach OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/runs/logs/2026-12-01/sed_fit; mkdir -p $L; cd runs
X="--extra scalarStreamTemp --extra scalarStreamOutflow --extra scalarStreamLatInflow --extra scalarWetlandFullArea --extra scalarWetlandSediment"
B="--inputs wolverine_stream_lake/summa_inputs --set wetlandMinDepth=19.9 --set wetlandShape=0.77"
r() { l=$1; shift; echo "$(date +%H:%M) $l"; python rerun_trials.py wolverine_stream_delta calibration_final 420 $X $B --label $l "$@" < /dev/null > $L/$l.log 2>&1 || echo "$l failed"; }
if [ $# -eq 0 ]; then r bed_nosed --set wetlandSedConc=0; else r bed_fit --set wetlandSedConc=$1 --set wetlandSettleVel=$2; fi
echo "$(date +%H:%M) done"
