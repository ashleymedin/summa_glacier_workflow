#!/bin/bash
#SBATCH --account=ees250064
#SBATCH --nodes=1
#SBATCH --time=00:50:00
#SBATCH --output=%x-%j.out
# The seed 42 search of each jobs file named, over three years in 8 trials, to check the copy: sbatch -J smoke -p debug -n 48 smoke.slurm JOBS...
source $SLURM_SUBMIT_DIR/env.anvil.bash; cd $G/runs
one() { c=$1; shift 10; s=$(date +%s); case $* in *sweml*) export SWE_METRIC=corr;; esac; python calibrate.py calibrate $c --search domain --population 4 --generations 2 --ranks 12 --name r17_smoke --cal-end 2009-09-30 "$@" < /dev/null > $SLURM_SUBMIT_DIR/logs/smoke_$c.log 2>&1; echo "$c exit $? $(( $(date +%s) - s )) s"; }
export -f one
(cd $SLURM_SUBMIT_DIR; cat "$@") | grep -v '^#' | grep -v _s43 | xargs -P 8 -L 1 bash -c 'one "$@"' _
python -W ignore - <<'P'
import netCDF4 as n, glob
for f in sorted(glob.glob("*/r17_smoke/output/*_calibration.nc")): o = n.Dataset(f)["objective"]; print(f.split("/")[0], o.target, o[:].round(2).tolist())
P
