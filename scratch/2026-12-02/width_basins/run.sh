#!/bin/bash
# Wetted width (multi-calib 91dac5da) on the other stream cases: each basin's reference trial at b = 0 and at its gauge's b,
# Q_ref its gauge's mean runoff (scratch/2026-12-02/width_exp). Inputs are copies with the two basin lines; the cases are untouched.
cd "$(dirname "$0")/../../../runs"; export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa OMPI_MCA_mpi_yield_when_idle=1
L=$PWD/logs/2026-12-02/width_basins; mkdir -p $L
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamInflow scalarStreamDepth scalarStreamWetFrac scalarStreamFrictionHeat scalarNetRadiation scalarWetlandFullArea; do X="$X --extra $v"; done
one() {  # case calibration trial b ref_runoff
  for w in 0:1.0e-07 $4:$5; do
    b=${w%%:*}; I=$1/summa_inputs_wb$b; rm -rf $I; cp -R $1/summa_inputs $I
    printf "%-26s| %12s | %12s | %12s\n" streamWidthExp $b 0.0 0.6 streamRefRunoff ${w#*:} 1.0e-09 1.0e-06 >> $I/basinParamInfo.txt
    python rerun_trials.py $1 $2 $3 $X --inputs $I --label wb$b < /dev/null > $L/$1_wb$b.log 2>&1 &
  done; wait; echo "$(date +%H:%M) $1 done"
}
one wolverine_stream_delta calibration_final 420 0.36 2.167e-07
one gulkana_stream calibration_final 440 0.32 7.475e-08
one slate_stream_short mc_added_full 147 0.32 1.207e-08
