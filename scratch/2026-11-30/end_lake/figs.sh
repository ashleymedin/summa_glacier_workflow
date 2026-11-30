#!/bin/bash
# glacier_forcing_runs.tex: Fig 10 without the two-stream network, and the end-of-run glaciers with Wolverine's lake in place of the imagery figures.
cd "$(dirname "$0")/../../.."; PY=/Users/amedin/miniconda3/envs/glacier/bin/python; F=~/Research/USask/Writeups/summa_sundials_svn/coldstream/streamtemp/figs
$PY scratch/2026-11-30/end_lake/lake_mask.py domains/wolverine.yaml S2C_6VUM_20260922_0_L2A data/domain_Wolverine/observations/lake_area/wolverine_lake_2026-09-22.tif
$PY plot_basin_setup.py $F/basin_setup_streams.pdf --streams --stations --reaches
$PY plot_lake_end.py $F/lake_end.pdf \
  wolverine:general:runs/wolverine_general/calibration_s43_rerun/sample_454_aligned:454 \
  wolverine:added:runs/wolverine_added_10b/calibration_s43_rerun/sample_420_aligned:420:runs/wolverine_stream_delta/calibration_final_rerun/sample_420_fetch \
  gulkana:general:runs/gulkana_general/calibration_s43_rerun/sample_465_aligned:465 gulkana:added:runs/gulkana_added_10b/calibration_rerun/sample_440_aligned:440 \
  --observed-lake wolverine:data/domain_Wolverine/observations/lake_area/wolverine_lake_2026-09-22.tif
