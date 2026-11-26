#!/bin/bash
# Why round 10's Gulkana general rises early in June: round 10 trial 465 with round 9's infiltration shape (qSurfScale 54.2), and round 9 trial 474 on round 10's code.
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r10 OMPI_MCA_mpi_yield_when_idle=1
L=logs/2026-11-26/gulkana_june; mkdir -p $L
python rerun_trials.py gulkana_general calibration_s43 465 --set qSurfScale=54.2 --label kinf54 < /dev/null > $L/kinf54.log 2>&1 &
python rerun_trials.py gulkana_general calibration_s43_1125r9 474 --label code10 < /dev/null > $L/code10.log 2>&1 &
wait; echo done
