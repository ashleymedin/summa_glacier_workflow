#!/bin/bash
# glacier_forcing_runs.tex Fig 9: end-of-run glaciers with the preferred stream setups, Wolverine's lake and delta (420_delta_ui) and Gulkana's fan (440_fan_ui), the reruns of Figs 2 and 3. Wolverine general: 454_ui_snow, its lake on the upland's snowfall.
cd "$(dirname "$0")/../../.."; PY=/Users/amedin/miniconda3/envs/glacier/bin/python; F=~/Research/USask/Writeups/summa_sundials_svn/coldstream/streamtemp/figs
$PY plot_lake_end.py $F/lake_end.pdf \
  wolverine:general:runs/wolverine_general/calibration_s43_rerun/sample_454_aligned:454:runs/wolverine_general_stream/calibration_s43_rerun/sample_454_ui_snow \
  wolverine:added:runs/wolverine_added_10b/calibration_s43_rerun/sample_420_aligned:420:runs/wolverine_stream_delta/calibration_final_rerun/sample_420_delta_ui \
  gulkana:general:runs/gulkana_general/calibration_s43_rerun/sample_465_aligned:465 \
  gulkana:added:runs/gulkana_added_10b/calibration_rerun/sample_440_aligned:440:runs/gulkana_stream/calibration_final_rerun/sample_440_fan_ui \
  --observed-lake wolverine:data/domain_Wolverine/observations/lake_area/wolverine_lake_2026-09-22.tif
