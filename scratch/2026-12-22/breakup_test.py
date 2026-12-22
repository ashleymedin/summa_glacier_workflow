#!/usr/bin/env python3
"""One-year runs of a stream case with mechanical breakup off and at several streamBreakupRatio, side by side, one core each.

    SUMMA_DIR=../summa_breakup scratch/2026-12-22/breakup_test.py salcha_general_stream_valley 2004-10-01 2005-09-30 off 0 0.5 1 1.5
"""
import os
import re
import shutil
import subprocess
import sys

WF = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(WF, "runs"))
from calibrate import SUMMA_DIR, config_text

OUT = ["scalarStreamIceRun", "scalarStreamIceInflow", "scalarStreamFrzStage", "scalarStreamBedIce", "scalarStreamDepth", "scalarStreamTemp",
       "scalarLakeIceThick", "scalarLakeLiqDepth", "scalarStreamOutflow", "scalarStreamInflowTemp", "scalarStreamLatInflowTemp", "scalarSWE",
       "scalarSnowDepth", "scalarRainPlusMelt", "nSnow", "nLake"]
case, start, end, *ratios = sys.argv[1:]
run_dir = os.path.join(WF, "runs", case)
procs = []
for r in ratios:
    work = os.path.join(run_dir, "breakup_test", f"ratio_{r}")
    settings = work + "_settings"
    for d in (work, settings):
        shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(os.path.join(run_dir, "summa_inputs"), settings)
    for d in ("output", "state"):
        os.makedirs(os.path.join(work, d))
    shutil.copy(os.path.join(settings, "coldState.nc"), os.path.join(work, "state"))
    if r != "off":
        with open(os.path.join(settings, "localParamInfo.txt"), "a") as f:
            f.write(f"streamBreakupRatio        | {float(r):12.4f} |       0.0000 |       3.0000\n")
    with open(os.path.join(settings, "outputControl.txt"), "a") as f:
        f.write("\n")
        f.writelines(f"{v:<26}| day | mean\n" for v in OUT)
    c = config_text(case, run_dir, settings, work, start, end, start, end, "dds", 1, 1, temperature=True)
    c = c[:c.index("\n[calibration]")].replace("write_timeseries = false", "write_timeseries = true").replace("write_Qreach = false", "write_Qreach = true")
    with open(os.path.join(work, "config.toml"), "w") as f:
        f.write(c)
    procs.append((r, subprocess.Popen([os.path.join(SUMMA_DIR, "bin", "summa_sundials_mizuroute.exe"), "-c", os.path.join(work, "config.toml")],
                                      cwd=work, stdout=open(os.path.join(work, "run.log"), "w"), stderr=subprocess.STDOUT)))
for r, p in procs:
    print(r, "exit", p.wait(), flush=True)
