#!/bin/zsh
# Slate Creek on valley floor / upland / alpine HRUs (domains/slate_creek_valley.yaml), built as slate_creek's from the HRUs on
cd ${0:a:h}/../../..
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH
D=data/domain_SlateCreekValley
set -e
python setup_glacier_domain.py domains/slate_creek_valley.yaml --steps era5 coldstate
python acquire_permafrost.py $D
python acquire_soil_organic.py $D
python wet_day_correction.py $D/forcing/SUMMA_input $D/observations/stations/193:bettles $D/forcing/SUMMA_input/wet_days_bettles --fit-years 2006 2011
echo BUILD DONE
