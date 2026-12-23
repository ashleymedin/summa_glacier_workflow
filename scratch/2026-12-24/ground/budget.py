#!/usr/bin/env python3
"""Surface heat budget (daily means, W m-2) by month at one HRU, and the soil's heat and top flux by HRU: budget.py RUN_FOLDER HRUID"""
import glob, sys
import numpy as np, pandas as pd, xarray as xr
run, h = sys.argv[1], int(sys.argv[2])
d = xr.open_dataset([x for x in glob.glob(f"{run}/output/*_day.nc") if "spinup" not in x][0]); i = list(d.hruId.values).index(h); t = pd.to_datetime(d.time.values) - pd.Timedelta(hours=21)
V = ["scalarGroundAbsorbedSolar", "scalarBelowCanopySolar", "scalarLWNetGround", "scalarSenHeatGround", "scalarLatHeatGround", "scalarGroundAdvectiveHeatFlux", "scalarGroundNetNrgFlux", "scalarLAI", "scalarCanairTemp", "scalarTotalET", "scalarSWE", "scalarTotalSoilIce", "scalarTotalSoilLiq"]
f = {v[6:]: d[v + "_mean"].isel(hru=i, dom=0).values for v in V if v + "_mean" in d}
f["CanairTemp"] = f["CanairTemp"] - 273.16; f["TotalET"] = f["TotalET"] * -86400
b = pd.DataFrame(f, t); print(run, "HRU", h); print(b.groupby(b.index.month).mean().round(1).to_string()); print("ET in mm/day; year mean", b.mean().round(2).to_dict())
