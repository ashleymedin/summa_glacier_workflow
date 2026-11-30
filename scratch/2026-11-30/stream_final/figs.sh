#!/bin/bash
# Figs 2, 3 and 7 of glacier_forcing_runs.tex on the final runs: round 10 general (Wolverine 454, Gulkana 465, seed 43) and round 10b
# added-data (Wolverine 420 seed 43, Gulkana 440 seed 42) with run.sh's stream-case reruns of the added trials (Gulkana's fan under each deep thermal option too); round-9 figures kept as *.r9.pdf.
cd "$(dirname "$0")/../../.."; PY=/Users/amedin/miniconda3/envs/glacier/bin/python; W=$PWD/scratch/2026-11-30/stream_final
F=~/Research/USask/Writeups/summa_sundials_svn/coldstream/streamtemp/figs; R=calibration_final_rerun
for f in wolverine_best gulkana_best lake_heat; do [ -e $F/$f.r9.pdf ] || cp -p $F/$f.pdf $F/$f.r9.pdf; done
$PY plot_setup_runs.py wolverine $F/wolverine_best.pdf wolverine_added_10b:calibration_s43_rerun:420:added wolverine_general:calibration_s43_rerun:454:general \
  temp:wolverine_stream_delta:$R:420_nolake:"added, no lake" temp:wolverine_stream_delta:$R:420_delta:"added, lake and delta" temp:wolverine_stream_delta:$R:420_fetch:"added, lake"
$PY plot_setup_runs.py gulkana $F/gulkana_best.pdf gulkana_added_10b:calibration_rerun:440:added gulkana_general:calibration_s43_rerun:465:general \
  temp:gulkana_stream:$R:440_nowet:"added, no fan" temp:gulkana_stream:$R:440_fan:"added, fan" temp:gulkana_stream:$R:440_scale:"added, fan with flow" \
  temp:gulkana_stream:$R:440_fan_none:"fan, deep thermal none" temp:gulkana_stream:$R:440_fan_aquiferTemp:"fan, aquiferTemp" \
  temp:gulkana_stream:$R:440_fan_airTempGW:"fan, airTempGW" temp:gulkana_stream:$R:440_fan_oldrule:"fan, groundwater at the bedrock base"
D=data/domain_Wolverine/observations
PYTHONPATH=scratch/2026-11-13 $PY $W/lake_heat.py runs/wolverine_stream_delta/$R $D/calibration $D/lake_area $F/lake_heat.pdf $W/tab_lake_heat.tex
