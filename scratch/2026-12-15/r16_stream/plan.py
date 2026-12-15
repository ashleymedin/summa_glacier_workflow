#!/usr/bin/env python3
"""Pins each round-16 pick (paper 1) on its stream case with the stream-only parameters at defaults; prints the rerun_trials.py command per case.

    plan.py
"""
import os, sys
import netCDF4 as nc4
HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.abspath(os.path.join(HERE, "../../../runs"))
sys.path.insert(0, RUNS)
from calibrate import STREAM_ONLY, calibration_file, search_of, searched_names  # noqa: E402

PICKS = [("wolverine_added_10b", "calibration_r16", 464, "wolverine_stream_delta", "calibration_r15"),
         ("wolverine_general", "calibration_r15_noflow", 392, "wolverine_general_stream", "calibration_r15_nse"),
         ("gulkana_added_10b", "calibration_r16_s43", 434, "gulkana_stream", "calibration_r15"),
         ("gulkana_general", "calibration_r16", 461, "gulkana_general_stream", sys.argv[1] if len(sys.argv) > 1 else "calibration_r15_s43")]
cmds = []
for case, name, s, scase, sname in PICKS:
    with nc4.Dataset(calibration_file(os.path.join(RUNS, case, name))) as d:
        pick = {n: float(d[n][s - 1]) for n in searched_names(search_of(os.path.join(RUNS, case, name))) if n in d.variables}
    sn = [n for n in searched_names(search_of(os.path.join(RUNS, scase, sname)))]
    stream = [n for n in sn if n in STREAM_ONLY]
    missing = [n for n in sn if n not in pick and n not in STREAM_ONLY]
    extra = [n for n in pick if n not in sn]
    pins = " ".join(f"--pin {n}={v!r}" for n, v in pick.items())
    cmds.append(f"python rerun_trials.py {scase} {sname} 1 {pins} $X --aligned --label r16_{s} --ranks 2 < /dev/null > $L/{scase}_r16_{s}.log 2>&1 &")
    print(f"# {case}:{s} -> {scase}/{sname}: stream-only {stream}; stream-folder names not in pick {missing}; pick names not searched there {extra}")

head = """#!/bin/bash
# Round-16 picks (paper 1) on the stream cases, stream parameters at their defaults, aligned, with the stream variables; sample 1 of the stage-1 folder only names the searched parameters, every value is pinned.
cd "$(dirname "$0")/../../../runs"
export PATH=/Users/amedin/miniconda3/envs/glacier/bin:$PATH OMPI_MCA_mpi_yield_when_idle=1 SUMMA_DIR=$HOME/Research/SummaSundials/summa
L=$(cd ../scratch/2026-12-15/r16_stream && pwd)
X=""; for v in scalarStreamTemp scalarStreamOutflow scalarStreamLatInflow scalarStreamWetFrac scalarWetlandFullArea scalarLakeIceThick scalarLakeWhiteIceThick scalarSnowDepth; do X="$X --extra $v"; done
"""
open(os.path.join(HERE, "run.sh"), "w").write(head + "\n".join(cmds) + "\nwait\necho \"done $(date)\" > $L/run.done\n")
