#!/usr/bin/env python3
"""A Matanuska case run from its start state with the upland snowfall multiplied, daily SWE and hourly soil temperature written: snow.py CASE FACTOR FIRST LAST LABEL"""
import os, re, shutil, subprocess, sys
import netCDF4 as n
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../runs"))
from calibrate import HERE, SUMMA_DIR, config_text
case, k, first, last, label = sys.argv[1], float(sys.argv[2]), *sys.argv[3:6]
w = f"{H}/w_{label}"; shutil.rmtree(w, ignore_errors=True); [os.makedirs(f"{w}/{d}") for d in ("output", "state")]
run = os.path.join(HERE, case); s = f"{w}/in"; shutil.copytree(f"{run}/summa_inputs", s, ignore=shutil.ignore_patterns("coldState_*"))
with n.Dataset(f"{s}/trialParams.nc", "a") as d: d["frozenPrecipMultip"][0, :] = k
open(f"{s}/outputControl.txt", "a").write("\nscalarSWE | 24\nscalarSnowDepth | 24\nmLayerTemp | 1\n")
t = config_text(case, run, s, w, first, last, first, last, "dds", 1, 1, temperature=False); t = t[:t.index("\n[calibration]")]
t = re.sub(r"write_timeseries *= *false", "write_timeseries = true", t); open(f"{w}/config.toml", "w").write(t); shutil.copy(f"{s}/coldState.nc", f"{w}/state/coldState.nc")
r = subprocess.run([f"{SUMMA_DIR}/bin/summa_sundials_mizuroute.exe", "-c", f"{w}/config.toml", "-r", "n"], cwd=w, stdout=open(f"{w}/run.log", "w"), stderr=subprocess.STDOUT)
print(label, "exit", r.returncode)
