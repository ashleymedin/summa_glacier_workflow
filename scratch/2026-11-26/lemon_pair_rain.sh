#!/bin/bash
# The Lemon pair rerun on the 1280 m station's rain gradient (a47e72c): lemon_grus and lemon_grus_snow rebuilt and spun up, then the same cheap
# search as lemon_pair_adv.sh (12 x 8, seed 42) on summa_r10, named cheap_rain, and evaluated, one case after the other (4 ranks).
cd "$(dirname "$0")/../.."; W=$PWD; S=$(cd ..; pwd); L=logs/2026-11-26lemon_rain; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$S/summa_r10 OMPI_MCA_mpi_yield_when_idle=1
mkdir -p runs/$L; echo "start $(date)"
for c in lemon_grus lemon_grus_snow; do
  python build_cases.py cases.yaml $c > runs/$L/build_$c.log 2>&1 || { echo "$c build failed"; exit 1; }
  (cd runs && python spinup.py $c > $L/spinup_$c.log 2>&1) || { echo "$c spin-up failed"; exit 1; }
done
cd runs
for c in lemon_grus lemon_grus_snow; do
  python calibrate.py calibrate $c --search domain --population 12 --generations 8 --ranks 4 --seed 42 --name cheap_rain < /dev/null > $L/calibrate_$c.log 2>&1 &&
    python calibrate.py evaluate $c --ranks 2 --jobs 2 --name cheap_rain < /dev/null > $L/evaluate_$c.log 2>&1 && echo "$c ok $(date)" || echo "$c failed $(date)"
done
echo "lemon_pair_rain done $(date)"
