#!/bin/bash
# 8 Dec overnight: once Wolverine's aquifer evaluation is done, rerun its balanced trial 133 for the figures; rebuild the Wolverine general
# stream case on its new forefield.json (path to the added-data front) and rerun 443; then every glacier_forcing_runs figure (setup_figs/figs.sh,
# with W and WG pointed at these runs) and wolverine_best / gulkana_best; summa_r12.
cd "$(dirname "$0")/../../.."; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12
caffeinate -ims -w $$ & disown
L=$PWD/scratch/2026-12-08/overnight; step() { n=$1; shift; echo "$(date '+%m-%d %H:%M') $n"; "$@" < /dev/null > $L/$n.log 2>&1 && echo "$(date '+%m-%d %H:%M') $n done" || { echo "$(date '+%m-%d %H:%M') $n failed"; exit 1; }; }
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamWetFrac scalarWetlandFullArea scalarLakeIceThick scalarLakeWhiteIceThick scalarSnowDepth; do X="$X --extra $v"; done
step build_wg python build_cases.py cases.yaml wolverine_general_stream
( cd runs && step spin_wg python spinup.py wolverine_general_stream && step wg python rerun_trials.py wolverine_general_stream calibration_r12 443 $X --aligned --label ff --ranks 2 )
while pgrep -f "calibrate.py evaluate wolverine_stream_delta" > /dev/null; do sleep 60; done
( cd runs && step w python rerun_trials.py wolverine_stream_delta stream_r12aq 133 $X --label aq --ranks 2 )
sed -i '' 's|^W=.*|W=runs/wolverine_stream_delta/stream_r12aq_rerun/sample_133_aq; WG=runs/wolverine_general_stream/calibration_r12_rerun/sample_443_ff|' scratch/2026-12-07/setup_figs/figs.sh
step figs scratch/2026-12-07/setup_figs/figs.sh
O=scratch/2026-12-07/wg_fig
step best_w python plot_setup_runs.py wolverine $O/wolverine_best.pdf wolverine_added_10b:calibration_r12_rerun:457:added wolverine_general:calibration_r12_rerun:443:general \
  temp:wolverine_stream_delta:stream_r12aq_rerun:133_aq:"added, lake and delta" temp:wolverine_general_stream:calibration_r12_rerun:443_ff:"general, lake and delta"
step best_g python plot_setup_runs.py gulkana $O/gulkana_best.pdf gulkana_added_10b:calibration_r12_s43_rerun:444:added gulkana_general:calibration_r12_s43_rerun:457:general \
  temp:gulkana_stream:stream_r12_rerun:76_fan:"added, fan" temp:gulkana_general_stream:calibration_r12_s43_rerun:457_fan:"general, fan"
for f in $O/wolverine_best.pdf $O/gulkana_best.pdf; do sips -s format png -Z 1600 $f --out ${f%.pdf}.png > /dev/null; done
echo "$(date '+%m-%d %H:%M') all done"
