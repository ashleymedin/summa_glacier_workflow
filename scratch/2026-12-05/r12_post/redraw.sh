#!/bin/bash
# glacier.tex Figs (wolverine_best, gulkana_best, glacier_end) from round 12's balanced trials of the merged seed fronts:
# general Wolverine 443 (seed 42), Gulkana 457 (seed 43); added-data Wolverine 457 (seed 42), Gulkana 444 (seed 43). Round 10b's kept as *.r10b.pdf.
WF=$(cd "$(dirname "$0")/../../.." && pwd)
PY=~/miniconda3/envs/glacier/bin/python
WG="wolverine_general calibration_r12_rerun 443"; GG="gulkana_general calibration_r12_s43_rerun 457"
WA="wolverine_added_10b calibration_r12_rerun 457"; GA="gulkana_added_10b calibration_r12_s43_rerun 444"
F=~/Research/USask/Writeups/summa_sundials_svn/glacier/figs
for f in $F/wolverine_best $F/gulkana_best $F/glacier_end; do [ -e $f.r10b.pdf ] || cp $f.pdf $f.r10b.pdf; done
spec() { echo "$1:$2:$3"; }; dir() { echo "$1/$2/sample_$3"; }
cd $WF
$PY plot_setup_runs.py wolverine $F/wolverine_best.pdf $(spec $WA):added $(spec $WG):general 2>&1 | tail -3
$PY plot_setup_runs.py gulkana $F/gulkana_best.pdf $(spec $GA):added $(spec $GG):general 2>&1 | tail -3
$PY plot_glacier_end.py $F/glacier_end.pdf wolverine:general:runs/$(dir $WG)_aligned:443 wolverine:added:runs/$(dir $WA)_aligned:457 \
  gulkana:general:runs/$(dir $GG)_aligned:457 gulkana:added:runs/$(dir $GA)_aligned:444 2>&1 | tail -3
