#!/bin/bash
# As run_fi.sh, with the macropore conductivity pinned too: run_mp.sh LABEL TUNDRA_K F_IMPEDE K_MACROPORE
cd "$(dirname "$0")/../../../runs"; S=$PWD/../scratch/2026-12-24/slate_ground; l=$1 k=$2 f=$3 m=$4; mkdir -p $S/logs
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa DISCHARGE_METRIC=nse OMPI_MCA_mpi_yield_when_idle=1 OMP_NUM_THREADS=1
T=$S/in_$l; rm -rf $T; cp -R slate_added/summa_inputs $T; printf '\n%s | 1\n' mLayerTemp iLayerConductiveFlux iLayerAdvectiveFlux mLayerVolFracLiq >> $T/outputControl.txt
python - $T $k <<'P'
import netCDF4 as n, numpy as np, sys
d = n.Dataset(sys.argv[1] + "/trialParams.nc", "a"); veg = n.Dataset(sys.argv[1] + "/attributes.nc")["vegTypeIndex"][:]
r = d["fieldCapacity"]; v = d.createVariable("fixedThermalCond_snow", "f8", r.dimensions); v[:] = np.broadcast_to(np.where(veg == 19, float(sys.argv[2]), 0.06), r.shape); print(r.dimensions, v[:])
P
X=(); for v in scalarTotalSoilIce scalarTotalSoilLiq scalarSoilDrainage scalarSurfaceRunoff scalarAquiferBaseflow scalarTotalET scalarRainPlusMelt; do X+=(--extra "$v"); done
nice -n 10 caffeinate -ims python rerun_trials.py slate_added r16_s43 477 --calibration-years --label $l --inputs $T --set f_impede=$f --pin k_macropore@upland=$m "${X[@]}" < /dev/null > $S/logs/$l.log 2>&1; echo "$l exit $?"; tail -1 $S/logs/$l.log
