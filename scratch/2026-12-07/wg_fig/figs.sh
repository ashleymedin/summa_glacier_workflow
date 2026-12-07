#!/bin/bash
# glacier_forcing_runs.tex wolverine_best, gulkana_best, lake_end and slate_best on round 12 (run.sh's reruns); drawn here, then copied to the paper's figs/
cd "$(dirname "$0")/../../.."; PY=/Users/amedin/miniconda3/envs/glacier/bin/python; O=scratch/2026-12-07/wg_fig
$PY plot_setup_runs.py wolverine $O/wolverine_best.pdf wolverine_added_10b:calibration_r12_rerun:457:added wolverine_general:calibration_r12_rerun:443:general \
  temp:wolverine_stream_delta:stream_r12_rerun:83_r12:"added, lake and delta" temp:wolverine_general_stream:calibration_r12_rerun:443_r12:"general, lake and delta"
$PY plot_setup_runs.py gulkana $O/gulkana_best.pdf gulkana_added_10b:calibration_r12_s43_rerun:444:added gulkana_general:calibration_r12_s43_rerun:457:general \
  temp:gulkana_stream:stream_r12_rerun:76_r12:"added, fan" temp:gulkana_general_stream:calibration_r12_s43_rerun:457_r12:"general, fan"
$PY plot_lake_end.py $O/lake_end.pdf \
  wolverine:general:runs/wolverine_general/calibration_r12_rerun/sample_443_aligned:443:runs/wolverine_general_stream/calibration_r12_rerun/sample_443_r12 \
  wolverine:added:runs/wolverine_added_10b/calibration_r12_rerun/sample_457_aligned:457:runs/wolverine_stream_delta/stream_r12_rerun/sample_83_r12 \
  gulkana:general:runs/gulkana_general/calibration_r12_s43_rerun/sample_457_aligned:457:runs/gulkana_general_stream/calibration_r12_s43_rerun/sample_457_r12 \
  gulkana:added:runs/gulkana_added_10b/calibration_r12_s43_rerun/sample_444_aligned:444:runs/gulkana_stream/stream_r12_rerun/sample_76_r12 \
  --observed-lake wolverine:data/domain_Wolverine/observations/lake_area/wolverine_lake_2026-09-22.tif
$PY plot_slate_runs.py $O/slate_best.pdf "slate_stream_org_pfwd:calibration_r13_rerun:131:added 131" "slate_stream_org_pfwd:calibration_r12_rerun:56_r13:added 56, round 12"
for f in wolverine_best gulkana_best lake_end slate_best; do sips -s format png $O/$f.pdf --out $O/$f.png >/dev/null; done
