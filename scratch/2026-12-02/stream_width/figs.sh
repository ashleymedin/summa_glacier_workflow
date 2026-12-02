#!/bin/bash
# glacier_forcing_runs.tex Figs 6-9 on the wetted-width reruns (run.sh): the setup figure with each stream case's reach and fan at the
# start, the Wolverine and Gulkana calibration figures with their stream reruns, and the end figure with every setup's wetlands and reach
cd "$(dirname "$0")/../../.."; PY=/Users/amedin/miniconda3/envs/glacier/bin/python
F=~/Research/USask/Writeups/summa_sundials_svn/coldstream/streamtemp/figs; R=calibration_final_rerun; G=calibration_s43_rerun
$PY plot_basin_setup.py $F/basin_setup_streams.pdf --streams --stations --reaches \
  --wetlands wolverine:general:wolverine_general_stream:runs/wolverine_general_stream/$G/sample_454_delta_width \
  wolverine:added:wolverine_stream_delta:runs/wolverine_stream_delta/$R/sample_420_delta_width \
  gulkana:general:gulkana_general_stream:runs/gulkana_general_stream/$G/sample_465_fan_width \
  gulkana:added:gulkana_stream:runs/gulkana_stream/$R/sample_440_fan_width
$PY plot_setup_runs.py wolverine $F/wolverine_best.pdf wolverine_added_10b:calibration_s43_rerun:420:added wolverine_general:$G:454:general \
  temp:wolverine_stream_delta:$R:420_delta_width:"added, lake and delta" temp:wolverine_general_stream:$G:454_delta_width:"general, lake and delta"
$PY plot_setup_runs.py gulkana $F/gulkana_best.pdf gulkana_added_10b:calibration_rerun:440:added gulkana_general:$G:465:general \
  temp:gulkana_stream:$R:440_fan_width:"added, fan" temp:gulkana_general_stream:$G:465_fan_width:"general, fan"
$PY plot_lake_end.py $F/lake_end.pdf \
  wolverine:general:runs/wolverine_general/$G/sample_454_aligned:454:runs/wolverine_general_stream/$G/sample_454_delta_width \
  wolverine:added:runs/wolverine_added_10b/$G/sample_420_aligned:420:runs/wolverine_stream_delta/$R/sample_420_delta_width \
  gulkana:general:runs/gulkana_general/$G/sample_465_aligned:465:runs/gulkana_general_stream/$G/sample_465_fan_width \
  gulkana:added:runs/gulkana_added_10b/calibration_rerun/sample_440_aligned:440:runs/gulkana_stream/$R/sample_440_fan_width \
  --observed-lake wolverine:data/domain_Wolverine/observations/lake_area/wolverine_lake_2026-09-22.tif
