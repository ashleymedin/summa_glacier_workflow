#!/bin/bash
# Wolverine general on a copy of its inputs with hyporhTdyn none (the built case still names the removed proxy)
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/logs/2026-12-03/area_conserve; S=$HOME/Research/SummaSundials
r() { lab=$1; dir=$2; SUMMA_DIR=$S/$dir python rerun_trials.py wolverine_general calibration_s43 454 --aligned --inputs wolverine_general/summa_inputs_nohyp --label $lab < /dev/null > $L/wolverine_general_$lab.log 2>&1; echo "$(date +%H:%M) wolverine_general $lab $?"; }
r base summa & r area summa_areadbg &
wait
