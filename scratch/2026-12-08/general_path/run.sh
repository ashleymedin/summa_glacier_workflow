#!/bin/bash
# The general stream cases on the added-data front (domains/*_general.yaml terminus): path along NHD to it, bed above; rebuilt,
# spun up and round 12's general trials rerun (Wolverine 443, Gulkana 457) on summa_r12, for Figs setupstreams, wolverine/gulkana_best, lakeend.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12
caffeinate -ims -w $$ & disown
L=$PWD/scratch/2026-12-08/general_path; step() { n=$1; shift; echo "$(date '+%H:%M') $n"; "$@" < /dev/null > $L/$n.log 2>&1 && echo "$(date '+%H:%M') $n done" || { echo "$(date '+%H:%M') $n failed"; exit 1; }; }
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamWetFrac scalarWetlandFullArea scalarLakeIceThick scalarLakeWhiteIceThick scalarSnowDepth; do X="$X --extra $v"; done
step build python build_cases.py cases.yaml wolverine_general_stream gulkana_general_stream
cd runs
step wg_spin python spinup.py wolverine_general_stream
step wg python rerun_trials.py wolverine_general_stream calibration_r12 443 $X --aligned --label r12 --ranks 2
step gg_spin python spinup.py gulkana_general_stream
step gg python rerun_trials.py gulkana_general_stream calibration_r12_s43 457 $X --aligned --label r12 --ranks 2
echo "$(date '+%H:%M') all done"
