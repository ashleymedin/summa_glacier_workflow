#!/usr/bin/env python3
"""After both seeds of a case's calibration end: merge their Pareto fronts over every objective (each scaled by its span on the merged front),
take the best-discharge, balanced, best-low-flow and best mass-change members, then post-process them as scratch/2026-11-17/paper1/post_cal.py does,
each in the calibration folder it came from: daily reruns, f_A from ITS_LIVE, the balanced member's aligned reruns and its glacier against the surveys.
Writes the picks to <log folder>/picks_<case>.txt.

    ./post_merge.py wolverine_general 2026-12-10r15 calibration_r15_nse calibration_r15_s43
    ./post_merge.py wolverine_added_10b 2026-12-10r15 calibration_r15 calibration_r15_s43 --skip-evaluate  # evaluations already run
"""
import glob
import os
import subprocess
import sys

import netCDF4 as nc4
import numpy as np

RUNS = os.path.dirname(os.path.abspath(__file__))
GLACIER = os.path.dirname(RUNS)
PY = sys.executable
VELOCITY = {f"{b}_{k}": f"data/domain_{d}/observations/storage/velocity/itslive_annual.npz"
            for b, d in (("wolverine", "Wolverine"), ("gulkana", "Gulkana")) for k, d in (("added", d), ("general", d + "_general"))}


def run(args, log):
    print(f"$ {' '.join(args)}", flush=True)
    with open(log, "a") as f:
        return subprocess.run(args, cwd=RUNS, stdout=f, stderr=subprocess.STDOUT).returncode


def merged_picks(case, names):
    """(folder, sample) of the best-discharge, balanced, best-low-flow and best mass-change members of the merged front over all objectives, its size, the targets and the balanced member's objectives."""
    rows = []
    for n in names:
        with nc4.Dataset(sorted(glob.glob(os.path.join(RUNS, case, n, "output", "*_calibration.nc")))[0]) as d:
            o = np.ma.filled(d["objective"][:].astype(float), np.nan)
            sense = [s.strip() for s in d["objective"].sense.split(",")]
            targets = [s.strip() for s in d["objective"].target.split(",")]
        rows += [(n, i + 1, o[i]) for i in range(len(o)) if np.isfinite(o[i]).all()]
    obj = np.array([r[2] for r in rows])
    loss = np.column_stack([-obj[:, k] if s == "maximize" else obj[:, k] for k, s in enumerate(sense)])
    front = [i for i in range(len(rows)) if not any((loss[j] <= loss[i]).all() and (loss[j] < loss[i]).any() for j in range(len(rows)))]
    f = loss[front]
    span = np.where(np.ptp(f, 0) > 0, np.ptp(f, 0), 1.0)
    bal = front[int(np.argmin(np.linalg.norm((f - f.min(0)) / span, axis=1)))]
    best = lambda k: front[int(np.argmin(f[:, k]))]  # noqa: E731
    mass = [k for k, t in enumerate(targets) if t not in ("discharge", "flow_low")][0]
    picks = {"discharge": best(targets.index("discharge")), "balanced": bal, "mass": best(mass)}
    if "flow_low" in targets:
        picks["flow_low"] = best(targets.index("flow_low"))
    return {k: rows[i][:2] for k, i in picks.items()}, len(front), targets, rows[bal][2]


def main():
    argv = sys.argv[1:]
    args = [a for a in argv if a != "--skip-evaluate"]
    case, logdir, names = args[0], os.path.join(RUNS, "logs", args[1]), args[2:]
    os.makedirs(logdir, exist_ok=True)
    log = os.path.join(logdir, f"post_{case}.log")
    picks, size, targets, objb = merged_picks(case, names)
    text = f"{case}: merged front of {size} over {', '.join(targets)}; " + "; ".join(f"{k} {v}" for k, v in picks.items()) \
        + "; balanced objectives " + " ".join(f"{v:.3f}" for v in objb)
    print(text, flush=True)
    open(os.path.join(logdir, f"picks_{case}.txt"), "w").write(text + "\n")
    for n in names:
        samples = sorted({s for f, s in picks.values() if f == n})
        if samples:
            run([PY, "rerun_trials.py", case, n, *map(str, samples), "--jobs", "2", "--ranks", "2"], log)
    name, s = picks["balanced"]
    run([PY, os.path.join(GLACIER, "glen_factor.py"), os.path.join(RUNS, case, f"{name}_rerun", f"sample_{s}"),
         os.path.join(GLACIER, VELOCITY.get(case, VELOCITY["_".join(case.split("_")[:2])]))], log)
    for n in names if "--skip-evaluate" not in argv else []:
        run([PY, "calibrate.py", "evaluate", case, "--name", n, "--ranks", "2", "--jobs", "2"], log)
    aligned = ["--targets", "discharge,mass_balance,wgms_amce", "--aligned", "--extra", "scalarGlceMelt", "--ranks", "2"]
    run([PY, "rerun_trials.py", case, name, str(s), *aligned, "--label", "aligned"], log)
    run([PY, "rerun_trials.py", case, name, str(s), *aligned, "--calibration-years", "--label", "aligned_cal"], log)
    basin = case.split("_")[0]
    domain = case if case.endswith("general") else basin
    run([PY, os.path.join(GLACIER, "compare_glacier_change.py"), os.path.join(GLACIER, "domains", f"{domain}.yaml"),
         os.path.join(RUNS, case, f"{name}_rerun", f"sample_{s}"),
         *(["--observations", os.path.join(GLACIER, "domains", f"{basin}.yaml")] if domain != basin else [])], log)
    print(f"{case}: done", flush=True)


if __name__ == "__main__":
    main()
