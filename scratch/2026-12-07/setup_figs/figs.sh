#!/bin/bash
# glacier_forcing_runs.tex setup figures without NHD's streams and lakes the model does not have: Wolverine/Gulkana on round 12's stream
# reruns (wg_fig/run.sh, general on the added-data front: 2026-12-08/general_path), Lemon on 342's stream rerun with its imagery lakes
# (2026-12-08/lemon_lakes), Slate on its fixed GRUs; lake_end and lemon_end to one style; the proglacial images before and after.
cd "$(dirname "$0")/../../.."; PY=/Users/amedin/miniconda3/envs/glacier/bin/python; O=scratch/2026-12-07/setup_figs
W=runs/wolverine_stream_delta/stream_r12aq_rerun/sample_133_aq; WG=runs/wolverine_general_stream/calibration_r12_rerun/sample_443_ff
K=runs/gulkana_stream/stream_r12_rerun/sample_76_fan; KG=runs/gulkana_general_stream/calibration_r12_s43_rerun/sample_457_fan
L=runs/lemon_stream_grus/calibration_pm_s43_rerun/sample_342_lakes2
$PY plot_basin_setup.py $O/basin_setup_streams.pdf --streams --no-nhd --image-box --stations --reaches \
  --wetlands wolverine:general:wolverine_general_stream:$WG wolverine:added:wolverine_stream_delta:$W \
  gulkana:general:gulkana_general_stream:$KG gulkana:added:gulkana_stream:$K
$PY plot_basin_setup.py $O/lemon_setup_streams.pdf --basins lemon_creek --streams --no-nhd --stations --reaches --glaciers --split \
  --reach-run $L --start-lakes lemon_stream_grus
$PY plot_basin_setup.py $O/slate_setup_streams.pdf --basins slate_creek --setups added --streams --no-nhd --reaches --split
$PY plot_lake_end.py $O/lake_end.pdf \
  wolverine:general:runs/wolverine_general/calibration_r12_rerun/sample_443_aligned:443:$WG \
  wolverine:added:runs/wolverine_added_10b/calibration_r12_rerun/sample_457_aligned:457:$W \
  gulkana:general:runs/gulkana_general/calibration_r12_s43_rerun/sample_457_aligned:457:$KG \
  gulkana:added:runs/gulkana_added_10b/calibration_r12_s43_rerun/sample_444_aligned:444:$K \
  --observed-lake wolverine:data/domain_Wolverine/observations/lake_area/wolverine_lake_2026-09-22.tif
$PY scratch/2026-12-01/lemon_lakes/plot_lemon_end.py $O/lemon_end.pdf runs/lemon_general_grus/calibration_r11_s43_rerun/sample_333_aligned:333 \
  runs/lemon_grus_snow/calibration_pm_s43_rerun/sample_342_aligned:342 $L
$PY plot_proglacial.py --start $O/proglacial.pdf wolverine gulkana  # each site's start (Landsat 2003-06) over its end (Esri), in place of the end alone
$PY plot_proglacial.py --start $O/lemon_proglacial.pdf lemon_creek
for f in $O/*.pdf; do sips -s format png -Z 1600 $f --out ${f%.pdf}.png > /dev/null; done
