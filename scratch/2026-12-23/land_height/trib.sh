#!/bin/bash
# The tributary cases again once a restart keeps the upland's own height too, label height2: trib.sh
cd "$(dirname "$0")/../../../runs"; L=$(cd ../scratch/2026-12-23/land_height && pwd)
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa_bank
while pgrep -f "_factor/config.toml" > /dev/null; do sleep 10; done
for a in "wolverine_general_trib onestage_16t 1023" "wolverine_delta_trib onestage_s43_16t 1048" "wolverine_added_10b calibration_r16 464" "gulkana_general calibration_r16 461"; do set -- $a; ( python rerun_trials.py $1 $2 $3 --label height2 --ranks 2 --extra scalarStreamSnowCover --extra scalarStreamWetFrac --extra scalarStreamSnowHeat --extra scalarStreamBankMelt < /dev/null > $L/$1_$3_2.log 2>&1; echo "$1 $3 exit $?" ) & done; wait
