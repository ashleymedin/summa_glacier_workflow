#!/bin/bash
# Lemon Creek's added-data setup recalibrated as round 10 (32 x 15, seeds 42 then 43, 4 ranks, summa_r10) after lemon_general_r10.sh exits:
# discharge, the stakes on Lemon Creek Glacier (G3), and WGMS on Thomas (G1) and Ptarmigan (G2) as the general setup scores them. Post-processing by hand.
cd "$(dirname "$0")/../../runs"
C=lemon_grus_snow; PY=/Users/amedin/miniconda3/envs/glacier/bin/python; L=logs/2026-12-01lemon_added_wgms
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa_r10 OMPI_MCA_mpi_yield_when_idle=1
mkdir -p $L
while pgrep -f "lemon_general_r10.sh|lemon_stakes2022.sh|lemon_post.py" > /dev/null; do sleep 300; done
$PY -c "import calibrate as c, sys; s = c.case_spec('$C'); sys.exit('wgms_gru' not in s['targets'] or 'geodetic' in s)" \
  || { echo "cases.yaml $C still scores Hugonnet; not started $(date)" | tee $L/not_started.log; exit 1; }
echo "start $(date)"
for s in 42 43; do
  case $s in 42) n=calibration_wgms;; *) n=calibration_wgms_s$s;; esac
  $PY calibrate.py calibrate $C --search domain --population 32 --generations 15 --ranks 4 --seed $s --name $n \
    < /dev/null > $L/calibrate_$n.log 2>&1 || echo "$C $n calibration exited $?" | tee -a $L/calibrate_$n.log
done
echo "done $(date)"
