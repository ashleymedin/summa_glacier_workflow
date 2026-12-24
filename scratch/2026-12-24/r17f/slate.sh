#!/bin/bash
# Slate from the map's start on summa_r17f, WY2006-15: general seed-43 trial 374 (snowfall 0.75, best discharge; 437 has 0.37) and added 477 with 0.16 W/m/K snow on the tundra. Waits for process $1.
cd "$(dirname "$0")/../../../runs"; S=$PWD/../scratch/2026-12-24; T=$S/r17f/in_tk16
while kill -0 $1 2>/dev/null; do sleep 10; done
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH
rm -rf $T; cp -R $S/slate_ground/in_tk20 $T
python - $T <<'P'
import netCDF4 as n, numpy as np, sys
d = n.Dataset(sys.argv[1] + "/trialParams.nc", "a"); v = d["fixedThermalCond_snow"]; x = v[:]; x[np.isclose(x, 0.20)] = 0.16; v[:] = x; print(np.unique(x))
P
export SUMMA_DIR=$HOME/Research/SummaSundials/summa_r17f DISCHARGE_METRIC=nse OMPI_MCA_mpi_yield_when_idle=1 OMP_NUM_THREADS=1 L=$S/r17f/logs
printf '%s\n' "slate_general r16_s43 374 snow75 $S/macropore_ice/in_general" "slate_added r16_s43 477 tk16 $T" | xargs -P 2 -L 1 bash -c 'nice -n 10 caffeinate -ims python rerun_trials.py $0 $1 $2 --label $3 --inputs $4 --calibration-years --ranks 2 \
  --extra scalarTotalSoilIce --extra scalarSoilDrainage --extra scalarSurfaceRunoff --extra scalarAquiferBaseflow --extra scalarTotalET --extra scalarRainPlusMelt --extra scalarSnowDepth > $L/$3.log 2>&1 < /dev/null; echo "$3 exit $?"'
