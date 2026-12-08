#!/bin/bash
# Lemon's upland rain and snow multipliers searched apart (upland_precip: split), everything else pinned at calibration_pm_s43
# trial 342; discharge only, 8 x 5; summa_r12. A cheap test of whether split multipliers keep Lemon's discharge without the autumn floor.
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_r12
caffeinate -ims -w $$ & disown
python calibrate.py calibrate lemon_grus_snow --search domain --population 8 --generations 5 --ranks 4 \
  --pin-trial calibration_pm_s43:342 --free precipMultip@upland frozenPrecipMultip@upland --targets discharge --name split_test < /dev/null
echo "$(date '+%m-%d %H:%M') done"
