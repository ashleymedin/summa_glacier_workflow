#!/bin/bash
# Run mizoguchi1990 and gulkana_wolverine under IDA with the old and new energy tolerances.
# usage: run_cases.sh <old exe> <new exe> <output dir>
OLD=$1; NEW=$2; OUT=$3; T=/Users/amedin/Research/SummaSundials/summa_test_cases/test_cases; W=/Users/amedin/Research/SummaSundials/summa_glacier_workflow/scratch/2026-12-08/ida_tol_balance
SET=$OUT/settings; mkdir -p $SET
for x in syntheticTestCases multiGruTestCases meta; do ln -sfn $T/settings/$x $SET/$x; done
cp $W/outputControl.txt $SET/outputControl.txt
for v in old new; do
  exe=$OLD; [ $v = new ] && exe=$NEW
  for c in mizoguchi1990 gulkana_wolverine; do
    if [ $c = mizoguchi1990 ]; then src=$T/settings/syntheticTestCases/mizoguchi1990/fileManagers/fileManager_mizoguchi1990.txt; g=1; else src=$T/settings/multiGruTestCases/gulkana_wolverine/fileManagers/fileManager_gulkana-wolverine.txt; g=2; fi
    d=$OUT/$c/$v; mkdir -p $d
    sed -e "s|<SOLVER>|ida|; s|<BASEDIR>|$T|; s|<PRECISION>|double_precision.txt|" \
        -e "s|^settingsPath .*|settingsPath '$SET/' !|" \
        -e "s|^outputPath .*|outputPath '$d/' !|" \
        -e "s|^outputControlFile .*|outputControlFile 'outputControl.txt' !|" $src > $d/fm.txt
    ( cd $d; /usr/bin/time -p $exe -m $d/fm.txt -s _$v -g 1 $g > run.log 2>&1 ) &
  done
done
wait
