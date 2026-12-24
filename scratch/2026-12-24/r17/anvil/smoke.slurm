#!/bin/bash
#SBATCH --account=ees250064
#SBATCH --nodes=1
#SBATCH --time=00:40:00
#SBATCH --output=%x-%j.out
# Every search of the jobs files over three years in 8 trials, to check the copy: sbatch -J r17-smoke -p debug -n 40 smoke.slurm
source $SLURM_SUBMIT_DIR/env.anvil.bash; cd $G/runs
one() { c=$1; q=$4; shift 10; python calibrate.py calibrate $c --search $q --population 4 --generations 2 --ranks 5 --name r17_smoke --cal-end 2009-09-30 "$@" < /dev/null > $SLURM_SUBMIT_DIR/logs/smoke_$c.log 2>&1; echo "$c exit $?"; }
export -f one
cat $SLURM_SUBMIT_DIR/{wolverine,gulkana,lemon}_17t_s43.jobs $SLURM_SUBMIT_DIR/lemon_17.jobs | grep -v '^#' | grep -v ' calibration_r17_s43 ' | xargs -P 8 -L 1 bash -c 'one "$@"' _
python -W ignore - <<'P'
import netCDF4 as n, glob
for f in sorted(glob.glob("*/r17_smoke/output/*_calibration.nc")): o = n.Dataset(f)["objective"]; print(f.split("/")[0], o.target, o[:].round(2).tolist())
P
