#!/bin/bash
# Gulkana's fan from the imagery on both setups (forefield: true, flat_area: forefield = s / 2k, k 600 s): forefield.py again on the
# general domains (their paths now run to the added-data front), both stream cases rebuilt and spun up, trials 76 (stream_r12) and 457
# (general) rerun, then the aquifer stream search on the new fan (aquifer/run_g.sh's), on summa_r12.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12
caffeinate -ims -w $$ & disown
L=$PWD/scratch/2026-12-08/gulkana_fan; step() { n=$1; shift; echo "$(date '+%m-%d %H:%M') $n"; "$@" < /dev/null > $L/$n.log 2>&1 && echo "$(date '+%m-%d %H:%M') $n done" || { echo "$(date '+%m-%d %H:%M') $n failed"; exit 1; }; }
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamWetFrac scalarWetlandFullArea scalarLakeIceThick scalarLakeWhiteIceThick scalarSnowDepth; do X="$X --extra $v"; done
# forefield.py on gulkana_general fits nothing now (acquire_streamflow.fetch_usgs returns 506 of the days): its path is the added-data one, so its forefield.json is copied from data/domain_Gulkana
# step ff_g python forefield.py domains/gulkana_general.yaml
# step ff_w python forefield.py domains/wolverine_general.yaml
step build python build_cases.py cases.yaml gulkana_stream gulkana_general_stream
cd runs
step spin python spinup.py gulkana_stream
step spin_g python spinup.py gulkana_general_stream
step g python rerun_trials.py gulkana_stream stream_r12 76 $X --label fan --ranks 2
step gg python rerun_trials.py gulkana_general_stream calibration_r12_s43 457 $X --aligned --label fan --ranks 2
while pgrep -f "calibrate.py evaluate lemon" > /dev/null; do sleep 60; done
step search python calibrate.py calibrate gulkana_stream --search stream --population 16 --generations 10 --ranks 4 \
  --pin-trial pin_r12:444 --free aquiferBaseflowRate aquiferBaseflowExp --name stream_r12aq
step evaluate python calibrate.py evaluate gulkana_stream --name stream_r12aq --ranks 2 --jobs 2
echo "$(date '+%m-%d %H:%M') all done"
