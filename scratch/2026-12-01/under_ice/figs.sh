#!/bin/bash
# Figs 2 and 3 of glacier_forcing_runs.tex with the stream reruns on multi-calib 8b9070dc (reach water at freezing under ice or snow,
# gwTemp airTemp), final.sh's *_ui; the previous figures kept as *.pre_ui.pdf. Fig 7 (lake area and infill) is unchanged.
cd "$(dirname "$0")/../../.."; PY=/Users/amedin/miniconda3/envs/glacier/bin/python
F=~/Research/USask/Writeups/summa_sundials_svn/coldstream/streamtemp/figs; R=calibration_final_rerun
for f in wolverine_best gulkana_best; do [ -e $F/$f.pre_ui.pdf ] || cp -p $F/$f.pdf $F/$f.pre_ui.pdf; done
$PY plot_setup_runs.py wolverine $F/wolverine_best.pdf wolverine_added_10b:calibration_s43_rerun:420:added wolverine_general:calibration_s43_rerun:454:general \
  temp:wolverine_stream_delta:$R:420_nolake_ui:"added, no lake" temp:wolverine_stream_delta:$R:420_delta_ui:"added, lake and delta" temp:wolverine_stream_delta:$R:420_fetch_ui:"added, lake"
$PY plot_setup_runs.py gulkana $F/gulkana_best.pdf gulkana_added_10b:calibration_rerun:440:added gulkana_general:calibration_s43_rerun:465:general \
  temp:gulkana_stream:$R:440_nowet_ui:"added, no fan" temp:gulkana_stream:$R:440_fan_ui:"added, fan" temp:gulkana_stream:$R:440_scale_ui:"added, fan with flow" \
  temp:gulkana_stream:$R:440_fan_ui_soilBase:"fan, gwTemp soilBase" temp:gulkana_stream:$R:440_fan_ui_aquiferTemp:"fan, gwTemp aquiferTemp"
