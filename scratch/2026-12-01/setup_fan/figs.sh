#!/bin/bash
# glacier_forcing_runs.tex: the setup figure with each stream case's reach and fan at the start of its run, Figs 2-3 with the chosen stream
# setup of each calibration (Wolverine lake and delta, Gulkana fan; both on the short tundra, reaches growing with the front, the general
# fan and lakes at the upland's snowfall), and the end figure with every setup's wetlands and reach at the end
cd "$(dirname "$0")/../../.."; PY=/Users/amedin/miniconda3/envs/glacier/bin/python
F=~/Research/USask/Writeups/summa_sundials_svn/coldstream/streamtemp/figs; R=calibration_final_rerun; G=calibration_s43_rerun
$PY plot_basin_setup.py $F/basin_setup_streams.pdf --streams --stations --reaches \
  --wetlands wolverine:general:wolverine_general_stream:runs/wolverine_general_stream/$G/sample_454_delta \
  wolverine:added:wolverine_stream_delta:runs/wolverine_stream_delta/$R/sample_420_delta_grow \
  gulkana:general:gulkana_general_stream:runs/gulkana_general_stream/$G/sample_465_fan_tied \
  gulkana:added:gulkana_stream:runs/gulkana_stream/$R/sample_440_fan_grow
$PY plot_setup_runs.py wolverine $F/wolverine_best.pdf wolverine_added_10b:calibration_s43_rerun:420:added wolverine_general:$G:454:general \
  temp:wolverine_stream_delta:$R:420_delta_grow:"added, lake and delta" temp:wolverine_general_stream:$G:454_delta:"general, lake and delta"
$PY plot_setup_runs.py gulkana $F/gulkana_best.pdf gulkana_added_10b:calibration_rerun:440:added gulkana_general:$G:465:general \
  temp:gulkana_stream:$R:440_fan_grow:"added, fan" temp:gulkana_general_stream:$G:465_fan_tied:"general, fan"
$PY plot_lake_end.py $F/lake_end.pdf \
  wolverine:general:runs/wolverine_general/$G/sample_454_aligned:454:runs/wolverine_general_stream/$G/sample_454_delta \
  wolverine:added:runs/wolverine_added_10b/$G/sample_420_aligned:420:runs/wolverine_stream_delta/$R/sample_420_delta_grow \
  gulkana:general:runs/gulkana_general/$G/sample_465_aligned:465:runs/gulkana_general_stream/$G/sample_465_fan_tied \
  gulkana:added:runs/gulkana_added_10b/calibration_rerun/sample_440_aligned:440:runs/gulkana_stream/$R/sample_440_fan_grow \
  --observed-lake wolverine:data/domain_Wolverine/observations/lake_area/wolverine_lake_2026-09-22.tif
