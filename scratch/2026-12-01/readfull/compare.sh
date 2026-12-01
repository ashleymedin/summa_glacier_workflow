#!/bin/bash
# SUMMA's gulkana_wolverine calibration test with readPerStep and with readFullSeries (in the summa_reach worktree's build): the trials' objectives should match.
T=$HOME/Research/SummaSundials/summa_reach/utils/test/test_calibration; D=$T/gulkana_wolverine/summa_inputs/modelDecisions.txt
O=$(cd "$(dirname "$0")" && pwd); export OMPI_MCA_mpi_yield_when_idle=1
cp $D $O/modelDecisions.orig
for m in readPerStep readFullSeries; do
  sed -i '' "s/^read_force  *[A-Za-z]*  */read_force                      $m  /" $D
  grep "^read_force" $D
  (time $T/test_calibration_gulkana_wolverine.sh 4 2 3) > $O/$m.log 2>&1
  cp $T/gulkana_wolverine_run/output/gulkana_wolverine_run0001_calibration.nc $O/$m.nc
done
cp $O/modelDecisions.orig $D; rm $O/modelDecisions.orig
/Users/amedin/miniconda3/envs/glacier/bin/python - $O <<'PY'
import sys, netCDF4 as n, numpy as np
a, b = (n.Dataset(f"{sys.argv[1]}/{m}.nc") for m in ("readPerStep", "readFullSeries"))
for v in a.variables:
    if a[v].dtype.kind == "f":
        x, y = np.ma.filled(a[v][:], np.nan), np.ma.filled(b[v][:], np.nan)
        print(v, "identical" if np.array_equal(x, y, equal_nan=True) else f"max diff {np.nanmax(np.abs(x - y))}")
PY
