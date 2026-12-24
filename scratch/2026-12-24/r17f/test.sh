#!/bin/bash
# Tests SUMMA 47f7aeea (summa_r17f) before 17t: a short stream_ice search with f_impede held above the parameter file's 10, then round 16t's Wolverine and Gulkana picks on summa_r17 and summa_r17f.
cd "$(dirname "$0")/../../../runs"; L=$PWD/../scratch/2026-12-24/r17f/logs; B=$HOME/Research/SummaSundials
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 OMP_NUM_THREADS=1
SUMMA_DIR=$B/summa_r17f nice -n 10 caffeinate -ims python calibrate.py calibrate gulkana_stream --search stream_ice --bounds f_impede=10.5,14 --cal-end 2006-09-30 --population 6 --generations 2 --ranks 4 --name test_ice \
  --obs flow=USGS_15478040_daily_flow_to2015.nc mb=gulkana_mass_balance_seasonal_to2015.nc > $L/search.log 2>&1 < /dev/null; echo "search exit $?"
printf '%s\n' "gulkana_stream onestage 1101 summa_r17" "gulkana_stream onestage 1101 summa_r17f" "wolverine_stream_delta onestage_s43 1048 summa_r17" "wolverine_stream_delta onestage_s43 1048 summa_r17f" | xargs -P 2 -L 1 bash -c \
  'SUMMA_DIR='$B'/$3 nice -n 10 caffeinate -ims python rerun_trials.py $0 $1 $2 --calibration-years --label $3 --ranks 2 > '$L'/$0_$3.log 2>&1 < /dev/null; echo "$0 $3 exit $?"'
