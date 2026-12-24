# Anvil environment for the glacier calibrations: the Sagehen modules, SUNDIALS, the conda env on scratch and the SUMMA build of the job.
module --force purge
module load gcc/14.2.0 openmpi/4.1.6 netcdf-fortran/4.5.3 openblas/0.3.27
export SUNDIALS_DIR=$HOME/Summa-Actors/utils/dependencies/install/sundials
export LD_LIBRARY_PATH=$SUNDIALS_DIR/lib64:${LD_LIBRARY_PATH:-}
export PATH=/anvil/scratch/x-avanb/envs/glacier/bin:$PATH
case "$SLURM_JOB_NAME" in r17t-*) export SUMMA_DIR=$HOME/models/summa_r17f;; *) export SUMMA_DIR=$HOME/models/summa_r17;; esac  # 17t searches f_impede on the later build
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMPI_MCA_mpi_yield_when_idle=1
export OMPI_MCA_hwloc_base_binding_policy=none  # else every small mpirun on the node pins to cores 0 and 1
export G=/anvil/scratch/x-avanb/gw17  # its own copy, so the older copy keeps the inputs its jobs read
