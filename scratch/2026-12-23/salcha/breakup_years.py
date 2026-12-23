#!/usr/bin/env python3
"""breakup_test.py with a calibration pick's parameters set in the stream case, over any years; one core per ratio, in <case>/breakup_<label>.

    SUMMA_DIR=../summa_breakup scratch/2026-12-23/salcha/breakup_years.py salcha_general_stream_valley salcha_general_valley/r16_s43:427 slowaq 2004-10-01 2026-07-31 \\
        off 0 0.5 1 1.5 --pin aquiferBaseflowExp=3 aquiferBaseflowRate=3.88e-6
"""
import argparse
import os
import shutil
import subprocess
import sys

import netCDF4 as nc4

WF = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(WF, "runs"))
from calibrate import SUMMA_DIR, calibration_file, config_text, fit12, search_of, searched_names, tie_open_water

OUT = ["scalarStreamIceRun", "scalarStreamIceInflow", "scalarStreamFrzStage", "scalarStreamBedIce", "scalarStreamDepth", "scalarStreamTemp",
       "scalarLakeIceThick", "scalarLakeLiqDepth", "scalarStreamOutflow", "scalarStreamInflowTemp", "scalarSWE", "scalarSnowDepth"]
TYPES = {"upland": 1, "wetland": 5, "stream": 6}
p = argparse.ArgumentParser()
p.add_argument("case"); p.add_argument("pick"); p.add_argument("label"); p.add_argument("start"); p.add_argument("end"); p.add_argument("ratios", nargs="+")
p.add_argument("--pin", nargs="+", default=[])
a = p.parse_args()
run_dir = os.path.join(WF, "runs", a.case)
cal, trial = a.pick.split(":"); cal = os.path.join(WF, "runs", cal)
with nc4.Dataset(calibration_file(cal)) as d:
    values = {n: float(d[n][int(trial) - 1]) for n in searched_names(search_of(cal)) if n in d.variables}
values.update({k: float(v) for k, v in (kv.split("=") for kv in a.pin)})
tie_open_water(a.case, os.path.join(run_dir, "summa_inputs"), values)
print(values, flush=True)
procs = []
for r in a.ratios:
    work = os.path.join(run_dir, f"breakup_{a.label}", f"ratio_{r}"); settings = work + "_settings"
    for d in (work, settings):
        shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(os.path.join(run_dir, "summa_inputs"), settings)
    for d in ("output", "state"):
        os.makedirs(os.path.join(work, d))
    shutil.copy(os.path.join(settings, "coldState.nc"), os.path.join(work, "state"))
    left = dict(values)
    with nc4.Dataset(os.path.join(settings, "trialParams.nc"), "a") as t, nc4.Dataset(os.path.join(settings, "coldState.nc")) as c:
        dom_type = c["domType"][0].T  # (dom, hru), as trialParams
        for k in values:
            name, _, dom = k.partition("@")
            if name in t.variables:  # overrides the parameter files; one value per domain and HRU
                v = t[name][:]
                v[dom_type == TYPES[dom] if dom else dom_type > 0] = left.pop(k)
                t[name][:] = v
    for name in ("localParamInfo.txt", "basinParamInfo.txt"):
        path = os.path.join(settings, name); out = []
        for line in open(path):
            key = line.split("|")[0].strip() if "|" in line and not line.lstrip().startswith("!") else ""
            if key in left:
                v = left.pop(key); lo, hi = (float(x.lower().replace("d", "e")) for x in line.split("|")[2:4])
                line = f"{key:<26}| {fit12(v)} | {fit12(min(lo, v))} | {fit12(max(hi, v))}\n"
            out.append(line)
        if name == "localParamInfo.txt" and r != "off":
            out.append(f"streamBreakupRatio        | {float(r):12.4f} |       0.0000 |       3.0000\n")
        open(path, "w").writelines(out)
    if left:
        sys.exit(f"not set: {left}")
    with open(os.path.join(settings, "outputControl.txt"), "a") as f:
        f.write("\n"); f.writelines(f"{v:<26}| day | mean\n" for v in OUT)
    c = config_text(a.case, run_dir, settings, work, a.start, a.end, a.start, a.end, "dds", 1, 1, temperature=True)
    c = c[:c.index("\n[calibration]")].replace("write_timeseries = false", "write_timeseries = true").replace("write_Qreach = false", "write_Qreach = true")
    open(os.path.join(work, "config.toml"), "w").write(c)
    procs.append((r, subprocess.Popen(["nice", "-n", "10", os.path.join(SUMMA_DIR, "bin", "summa_sundials_mizuroute.exe"), "-c", os.path.join(work, "config.toml")],
                                      cwd=work, stdout=open(os.path.join(work, "run.log"), "w"), stderr=subprocess.STDOUT)))
for r, q in procs:
    print(r, "exit", q.wait(), flush=True)
