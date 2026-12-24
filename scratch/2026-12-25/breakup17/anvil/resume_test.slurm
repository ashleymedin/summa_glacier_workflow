#!/bin/bash
#SBATCH --account=ees250064
#SBATCH --nodes=1
#SBATCH --time=01:30:00
#SBATCH --output=%x-%j.out
# Continues the Matanuska smoke search from its first generation: sbatch -J resume -p debug -n 12 resume_test.slurm
source $SLURM_SUBMIT_DIR/env.anvil.bash; cd $G/runs
python calibrate.py calibrate matanuska_general_valley --search domain --population 4 --generations 2 --ranks 5 --name r17_smoke --cal-end 2009-09-30 --targets discharge wgms_amce --resume < /dev/null; echo "exit $?"
grep NSGA matanuska_general_valley/r17_smoke/run.log
