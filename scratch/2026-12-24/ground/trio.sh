#!/bin/bash
# Slate and Salcha with the old soil conductivity, Johansen's and Cote-Konrad's, all on summa_soilk.
cd "$(dirname "$0")"; export SUMMA_DIR=$HOME/Research/SummaSundials/summa_soilk
for w in slate salcha; do for m in funcSoilWet johansen75 coteKon2005; do THC=$m ./run.sh $w g_$m & sleep 2; done; done; wait
