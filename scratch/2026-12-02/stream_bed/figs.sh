#!/bin/bash
# Figs 7-9 on the bed-path reruns (stream_bed/run.sh): multi-calib b8b58479, gwTemp soilBase, the reach growing up the bed under the ice
cd "$(dirname "$0")/../../.."; PY=/Users/amedin/miniconda3/envs/glacier/bin/python
O=scratch/2026-12-02/stream_bed/figs; mkdir -p $O; R=calibration_final_rerun; G=calibration_s43_rerun
for gw in bed; do
  $PY plot_setup_runs.py wolverine $O/wolverine_best_$gw.pdf wolverine_added_10b:calibration_s43_rerun:420:added wolverine_general:$G:454:general \
    temp:wolverine_stream_delta:$R:420_$gw:"added, lake and delta" temp:wolverine_general_stream:$G:454_$gw:"general, lake and delta"
  $PY plot_setup_runs.py gulkana $O/gulkana_best_$gw.pdf gulkana_added_10b:calibration_rerun:440:added gulkana_general:$G:465:general \
    temp:gulkana_stream:$R:440_$gw:"added, fan" temp:gulkana_general_stream:$G:465_$gw:"general, fan"
  $PY plot_lake_end.py $O/lake_end_$gw.pdf \
    wolverine:general:runs/wolverine_general/$G/sample_454_aligned:454:runs/wolverine_general_stream/$G/sample_454_$gw \
    wolverine:added:runs/wolverine_added_10b/$G/sample_420_aligned:420:runs/wolverine_stream_delta/$R/sample_420_$gw \
    gulkana:general:runs/gulkana_general/$G/sample_465_aligned:465:runs/gulkana_general_stream/$G/sample_465_$gw \
    gulkana:added:runs/gulkana_added_10b/calibration_rerun/sample_440_aligned:440:runs/gulkana_stream/$R/sample_440_$gw \
    --observed-lake wolverine:data/domain_Wolverine/observations/lake_area/wolverine_lake_2026-09-22.tif
done
for f in $O/*.pdf; do pdftoppm -png -r 90 -singlefile $f ${f%.pdf}; done
