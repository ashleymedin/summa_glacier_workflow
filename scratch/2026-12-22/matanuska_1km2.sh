#!/bin/sh
# Matanuska valley domain without glaciers under 1 km2 (min_model_km2): every step from the glacier extension on.
cd "$(dirname "$0")/../.." && export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH
python setup_glacier_domain.py domains/matanuska_valley.yaml --steps extend bands upland hrus vegetation zonal era5 coldstate &&
python acquire_permafrost.py data/domain_MatanuskaValley && python acquire_soil_organic.py data/domain_MatanuskaValley
echo "exit $?"
