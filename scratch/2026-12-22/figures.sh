#!/bin/bash
# The four basin figures of glacier_forcing_runs.tex from the 16t picks' reruns (rerun_aligned.sh): figures.sh <figs folder>
cd "$(dirname "$0")/../.."; P="$HOME/miniconda3/envs/glacier/bin/python -W ignore"; F=$1
$P plot_setup_runs.py wolverine $F/wolverine_best.pdf wolverine_stream_delta:onestage_s43:1048:added wolverine_general_stream:onestage:1023:general \
  temp:wolverine_stream_delta:onestage_s43_rerun:1048_aligned:added temp:wolverine_general_stream:onestage_rerun:1023_aligned:general
$P plot_setup_runs.py gulkana $F/gulkana_best.pdf gulkana_stream:onestage:1101:added gulkana_general_stream:onestage_s43:1115:general \
  temp:gulkana_stream:onestage_rerun:1101_aligned:added temp:gulkana_general_stream:onestage_s43_rerun:1115_aligned:general
$P scratch/2026-11-30/plot_lemon_runs.py $F/lemon_best.pdf lemon_stream_grus:onestage:819:added lemon_general_stream:onestage:625:general \
  temp:lemon_stream_grus:onestage_rerun:819_aligned:added temp:lemon_general_stream:onestage_rerun:625_aligned:general
$P plot_slate_runs.py $F/slate_best.pdf slate_added_stream:onestage_rerun:1125_aligned:added slate_general_stream:onestage_rerun:1137_aligned:general
