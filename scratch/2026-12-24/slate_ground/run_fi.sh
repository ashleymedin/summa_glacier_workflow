#!/bin/bash
# As run.sh, with SUMMA's ice impedance set too: run_fi.sh LABEL TUNDRA_K F_IMPEDE  (CLM's 6 on ice over porosity is 6/0.43 = 14 on SUMMA's volumetric ice)
cd "$(dirname "$0")/../../../runs"; S=$PWD/../scratch/2026-12-24/slate_ground; l=$1 k=$2 f=$3; mkdir -p $S/logs
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH SUMMA_DIR=$HOME/Research/SummaSundials/summa DISCHARGE_METRIC=nse OMPI_MCA_mpi_yield_when_idle=1 OMP_NUM_THREADS=1
T=$S/in_$l; rm -rf $T; cp -R slate_added/summa_inputs $T; printf '\n%s | 1\n' mLayerTemp iLayerConductiveFlux iLayerAdvectiveFlux mLayerVolFracLiq >> $T/outputControl.txt
python - $T $k <<'P'
import netCDF4 as n, numpy as np, sys
d = n.Dataset(sys.argv[1] + "/trialParams.nc", "a"); veg = n.Dataset(sys.argv[1] + "/attributes.nc")["vegTypeIndex"][:]
r = d["fieldCapacity"]; v = d.createVariable("fixedThermalCond_snow", "f8", r.dimensions); v[:] = np.broadcast_to(np.where(veg == 19, float(sys.argv[2]), 0.06), r.shape); print(r.dimensions, v[:])
P
X=(); for v in scalarTotalSoilIce scalarTotalSoilLiq scalarSoilDrainage scalarSurfaceRunoff scalarAquiferBaseflow scalarTotalET scalarRainPlusMelt; do X+=(--extra "$v"); done
nice -n 10 caffeinate -ims python rerun_trials.py slate_added r16_s43 477 --calibration-years --label $l --inputs $T --set f_impede=$f "${X[@]}" < /dev/null > $S/logs/$l.log 2>&1; echo "$l exit $?"; tail -1 $S/logs/$l.log
