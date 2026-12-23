#!/bin/bash
# Daily-output reruns of Salcha picks over the calibration years, inside a running allocation: salcha_diag.sh
cd /anvil/scratch/x-avanb/summa_glacier_workflow/anvil; source env.anvil.bash
export SUMMA_DIR=$HOME/models/summa_breakup DISCHARGE_METRIC=nse SWE_METRIC=corr OMPI_MCA_hwloc_base_binding_policy=none
unset ${!SLURM_@}
cd ../runs
X="--extra scalarAquiferBaseflow --extra scalarSurfaceRunoff --extra scalarSoilDrainage --extra scalarSoilBaseflow --extra scalarTotalSoilIce --extra scalarTotalSoilLiq --extra scalarTotalET --extra scalarRainPlusMelt --extra mLayerTemp"
python rerun_trials.py salcha_general_valley r16_s43 427 439 469 --jobs 3 --calibration-years --label diag $X > ../anvil/logs/diag_s43.log 2>&1 &
python rerun_trials.py salcha_general_valley r16 467 478 --jobs 2 --calibration-years --label diag $X > ../anvil/logs/diag_s42.log 2>&1 &
wait
