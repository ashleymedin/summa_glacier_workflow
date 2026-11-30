#!/bin/bash
# The final runs of glacier.tex: round 10 general and round 10b added-data.
# Paper-1 Figs 3-5 (glacier.tex) and the coldstream imagery/area figures from the balanced trials of the merged seed fronts: round 10 general
# (Wolverine 454, Gulkana 465, seed 43) and round 10b added-data without the precipitation rises (Wolverine 420 seed 43, Gulkana 440 seed 42); round-9 figures kept as *.r9.pdf.
WF=$(cd "$(dirname "$0")/../../.." && pwd)
PY=~/miniconda3/envs/glacier/bin/python
WG="wolverine_general calibration_s43_rerun 454"; GG="gulkana_general calibration_s43_rerun 465"
WA="wolverine_added_10b calibration_s43_rerun 420"; GA="gulkana_added_10b calibration_rerun 440"
F=~/Research/USask/Writeups/summa_sundials_svn/glacier/figs
S=~/Research/USask/Writeups/summa_sundials_svn/coldstream/streamtemp/figs
for f in $F/wolverine_best $F/gulkana_best $F/glacier_end $S/wolverine_imagery $S/gulkana_imagery $S/glacier_area; do
  [ -e $f.r9.pdf ] || cp $f.pdf $f.r9.pdf
done
spec() { echo "$1:$2:$3"; }; dir() { echo "$1/$2/sample_$3"; }
cd $WF
$PY plot_setup_runs.py wolverine $F/wolverine_best.pdf $(spec $WA):added $(spec $WG):general 2>&1 | tail -1
$PY plot_setup_runs.py gulkana $F/gulkana_best.pdf $(spec $GA):added $(spec $GG):general 2>&1 | tail -1
$PY plot_glacier_end.py $F/glacier_end.pdf wolverine:general:runs/$(dir $WG)_aligned:454 wolverine:added:runs/$(dir $WA)_aligned:420 \
  gulkana:general:runs/$(dir $GG)_aligned:465 gulkana:added:runs/$(dir $GA)_aligned:440 2>&1 | tail -1
cd $S || exit 1
$PY plot_glacier_imagery.py wolverine_imagery.pdf wolverine $(dir $WA)=added-data $(dir $WG)=general 2>&1 | tail -1
$PY plot_glacier_imagery.py gulkana_imagery.pdf gulkana $(dir $GA)=added-data $(dir $GG)=general 2>&1 | tail -1
$PY plot_glacier_area.py glacier_area.pdf Wolverine:$(dir $WA)=added-data,$(dir $WG)=general Gulkana:$(dir $GA)=added-data,$(dir $GG)=general 2>&1 | tail -4
