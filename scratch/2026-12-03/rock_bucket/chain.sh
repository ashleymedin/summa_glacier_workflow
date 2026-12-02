#!/bin/bash
# base, rock, then the melt build (rock-bucket with the open-stream melt switched on) and its run
D=$(dirname "$0"); S=$HOME/Research/SummaSundials
$D/run.sh base $S/summa && $D/run.sh rock $S/summa_rock || exit 1
cp /private/tmp/claude-598/-Users-amedin-Research-SummaSundials-summa/cdb87372-7fd2-4d80-8837-5e3edcf69e18/scratchpad/coupled_em_both.f90 $S/summa_rock/build/source/engine/coupled_em.f90
(cd $S/summa_rock && env FC=/opt/local/bin/gfortran LIBRARY_LINKS='-llapack' cmake --build build/cmake_build_mizu --target all -j 8 > /dev/null 2>&1) || { echo "melt build failed"; exit 1; }
$D/run.sh melt $S/summa_rock
