#!/bin/bash
# Salcha with Johansen's soil conductivity: air 1.4 C colder (relative humidity and sky emissivity kept), bedrock below the soil, both; and the peat Kersten number with the colder air.
cd "$(dirname "$0")"; export SUMMA_DIR=$HOME/Research/SummaSundials/summa_soilk; C="--forcing salcha_general_valley/forcing_cold14"
THC=johansen75 ./run.sh salcha g_joh_cold $C & sleep 2
THC=johansen75 DEEP=bedrockLyrs ./run.sh salcha g_joh_deep & sleep 2
THC=johansen75 DEEP=bedrockLyrs ./run.sh salcha g_joh_cold_deep $C & sleep 2
THC=coteKon2005 ./run.sh salcha g_ck_cold $C & wait
