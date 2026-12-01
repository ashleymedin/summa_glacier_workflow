#!/usr/bin/env python3
"""Each paper-1 balanced trial's driver scores (calibration start to the end), as built and with the canopy fix."""
import glob
import os

import netCDF4 as nc

RUNS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../runs")
for case, rerun, s in (("wolverine_general", "calibration_s43_rerun", 454), ("wolverine_added_10b", "calibration_s43_rerun", 420),
                       ("gulkana_general", "calibration_s43_rerun", 465), ("gulkana_added_10b", "calibration_rerun", 440)):
    for label in ("mc_base", "mc_height", "mc_canopy"):
        f = glob.glob(os.path.join(RUNS, case, rerun, f"sample_{s}_{label}", "output", "*calibration.nc"))
        if f:
            d = nc.Dataset(f[0])
            print(f"{case:20s} {s} {label:10s}", d["objective"].target, d["objective"][0].round(3))
