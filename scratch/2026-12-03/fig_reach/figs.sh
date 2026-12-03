#!/bin/bash
# glacier_forcing_runs.tex Figs 6 and 9 on the bed-path reruns of Figs 7-8 (scratch/2026-12-02/stream_bed): each reach at its start and
# end on the path up the bed under the ice, one observed plain per glacier, one fan colour
cd "$(dirname "$0")/../../.."; PY=/Users/amedin/miniconda3/envs/glacier/bin/python
F=~/Research/USask/Writeups/summa_sundials_svn/coldstream/streamtemp/figs; R=calibration_final_rerun; G=calibration_s43_rerun
W=runs/wolverine_stream_delta/$R/sample_420_bed; WG=runs/wolverine_general_stream/$G/sample_454_bed
K=runs/gulkana_stream/$R/sample_440_bed; KG=runs/gulkana_general_stream/$G/sample_465_bed
$PY plot_basin_setup.py $F/basin_setup_streams.pdf --streams --stations --reaches \
  --wetlands wolverine:general:wolverine_general_stream:$WG wolverine:added:wolverine_stream_delta:$W \
  gulkana:general:gulkana_general_stream:$KG gulkana:added:gulkana_stream:$K
$PY plot_lake_end.py $F/lake_end.pdf \
  wolverine:general:runs/wolverine_general/$G/sample_454_aligned:454:$WG \
  wolverine:added:runs/wolverine_added_10b/$G/sample_420_aligned:420:$W \
  gulkana:general:runs/gulkana_general/$G/sample_465_aligned:465:$KG \
  gulkana:added:runs/gulkana_added_10b/calibration_rerun/sample_440_aligned:440:$K \
  --observed-lake wolverine:data/domain_Wolverine/observations/lake_area/wolverine_lake_2026-09-22.tif
