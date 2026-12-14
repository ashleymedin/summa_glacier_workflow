#!/bin/bash
#SBATCH --account=ees250064
#SBATCH --nodes=1
#SBATCH --time=24:00:00
#SBATCH --output=%x-%j.out
# Runs every search listed in a jobs file at once on this allocation, then evaluates each: sbatch -J NAME --partition=P --ntasks=N batch.slurm JOBS RANKS
# A jobs line: SUMMA_BUILD SWE_METRIC case name [calibrate.py options...]  (SUMMA_BUILD = folder in ~/models; '-' keeps kge)
source $SLURM_SUBMIT_DIR/env.anvil.bash
JOBS=$SLURM_SUBMIT_DIR/$1 RANKS=$2; export RANKS
mkdir -p $SLURM_SUBMIT_DIR/logs; export LOGS=$SLURM_SUBMIT_DIR/logs
one() {
  build=$1 swe=$2 c=$3 n=$4; shift 4
  export SUMMA_DIR=$HOME/models/$build; [ "$swe" = - ] || export SWE_METRIC=$swe
  cd $G/runs
  python calibrate.py calibrate $c --search domain --ranks $RANKS --name $n "$@" < /dev/null > $LOGS/cal_${c}_$n.log 2>&1 || { echo "$(date '+%a %H:%M') $c $n calibration exited $?"; return; }
  t=$(python -c "import netCDF4 as n,glob; print(' '.join(s.strip() for s in n.Dataset(glob.glob('$c/$n/output/*_calibration.nc')[0])['objective'].target.split(',')))")
  python calibrate.py evaluate $c --name $n --targets $t --ranks 2 --jobs $((RANKS / 2)) < /dev/null > $LOGS/eval_${c}_$n.log 2>&1 || echo "$(date '+%a %H:%M') $c $n evaluation exited $?"
  echo "$(date '+%a %H:%M') $c $n done"
}
export -f one
grep -v '^#' $JOBS | grep . | xargs -P 64 -L 1 bash -c 'one "$@"' _
