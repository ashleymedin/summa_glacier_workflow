#!/bin/bash
#SBATCH --account=ees250064
#SBATCH --nodes=1
#SBATCH --time=24:00:00
#SBATCH --output=%x-%j.out
# Every search of a jobs file at once, each evaluated as it ends: sbatch -J NAME -p wholenode -n N batch.slurm JOBS RANKS. A jobs line: case name [calibrate.py options...]
source $SLURM_SUBMIT_DIR/env.anvil.bash
export RANKS=$2 LOGS=$SLURM_SUBMIT_DIR/logs; mkdir -p $LOGS
one() {
  c=$1 n=$2; shift 2; cd $G/runs
  python calibrate.py calibrate $c --ranks $RANKS --name $n "$@" < /dev/null > $LOGS/cal_${c}_$n.log 2>&1 || { echo "$(date '+%a %H:%M') $c $n calibration failed"; return; }
  echo "$(date '+%a %H:%M') $c $n searched"
  t=$(python -W ignore -c "import netCDF4 as n,glob; print(' '.join(dict.fromkeys('wgms_gru' if s.strip().startswith('wgms_amce_') else s.strip() for s in n.Dataset(glob.glob('$c/$n/output/*_calibration.nc')[0])['objective'].target.split(','))))")
  python calibrate.py evaluate $c --name $n --targets $t --ranks 2 --jobs $((RANKS / 2)) < /dev/null > $LOGS/eval_${c}_$n.log 2>&1; echo "$(date '+%a %H:%M') $c $n evaluation exit $?"
}
export -f one
grep -v '^#' $SLURM_SUBMIT_DIR/$1 | grep . | xargs -P 64 -L 1 bash -c 'one "$@"' _
