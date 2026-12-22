#!/usr/bin/env python3
"""One plain run of a case at its default parameters, for its time, peak memory and output size.

    SUMMA_DIR=../summa_breakup scratch/2026-12-22/one_year.py <case> 2004-10-01 2005-09-30 <work dir>
"""
import os, shutil, subprocess, sys
WF = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(WF, "runs"))
from calibrate import SUMMA_DIR, config_text
case, start, end, work = sys.argv[1:]
run_dir, settings = os.path.join(WF, "runs", case), work + "_settings"
for d in (work, settings): shutil.rmtree(d, ignore_errors=True)
shutil.copytree(os.path.join(run_dir, "summa_inputs"), settings)
for d in ("output", "state"): os.makedirs(os.path.join(work, d))
shutil.copy(os.path.join(settings, "coldState.nc"), os.path.join(work, "state"))
c = config_text(case, run_dir, settings, work, start, end, start, end, "dds", 1, 1, temperature="stream" in case)
c = c[:c.index("\n[calibration]")].replace("write_timeseries = false", "write_timeseries = true")
open(os.path.join(work, "config.toml"), "w").write(c)
r = subprocess.run(["/usr/bin/time", "-l", os.path.join(os.path.abspath(SUMMA_DIR), "bin", "summa_sundials_mizuroute.exe"), "-c", os.path.join(work, "config.toml")],
                   cwd=work, stdout=open(os.path.join(work, "run.log"), "w"), stderr=subprocess.STDOUT)
print(case, "exit", r.returncode)
