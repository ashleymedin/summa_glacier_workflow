#!/usr/bin/env python3
"""Rerun front members of a calibration with daily output, for plotting.

Each trial is rerun as calibrate.py evaluate reruns it (parameters pinned, spin-up at the defaults over the year
before the calibration start, to the end of the evaluation years), but with write_timeseries (and mizuRoute's reach discharge and temperature) on, daily means of runoff, glacier and snow variables and yearly glacier surface and debris grids added to its outputControl, in
<case>/<name>_rerun/sample_<n>. --inputs reruns them on other summa_inputs than the case's, such as a rebuilt domain's.

    ./rerun_trials.py gulkana_added calibration 451 455 411 --jobs 3
    ./rerun_trials.py gulkana_added calibration 384 --set wallErosionRate=0 --label wall0
    ./rerun_trials.py gulkana_added calibration 384 --pin glacierWindFactor=0.59 --forcing <dir> --label f1
    ./rerun_trials.py wolverine_stream_delta stream_cheap_r9 79 --drop wetlandWindFactor --label simpler
    ./rerun_trials.py gulkana_added calibration 384 --massbal gulkana_balance_profile.txt --label usgsmb
    ./rerun_trials.py gulkana_general calibration 370 --targets discharge,mass_balance,wgms_amce --aligned --label aligned
"""

import argparse
import os
import re
import shutil
import threading
from concurrent.futures import ThreadPoolExecutor

import netCDF4 as nc4

from calibrate import HERE, calibration_file, case_spec, config_text, fit12, periods, pin_settings, run_driver, search_of, searched_names, \
    tie_open_water

OUTPUTS = ["averageRoutedRunoff", "glacierRoutedRunoff", "basin__GlacierMassChange", "basin__GlacierArea",
           "basin__SurfaceRunoff", "basin__AquiferBaseflow", "scalarSWE", "scalarRainfall", "scalarSnowfall",
           "scalarGlacierMelt", "scalarAquiferStorage", "DOMarea", "DOMelev",
           "glacMass4AreaChange"]  # each domain's mass change since the last area update, which the flow model fits
GRIDS = ["surface_elev", "debris_thick"]  # glacier surface and debris maps at each year's end


SETUP = threading.Lock()


def set_defaults(settings, overrides):
    """Each named parameter's default set to its value, the bounds widened to hold it."""
    for name in ("localParamInfo.txt", "basinParamInfo.txt"):
        path = os.path.join(settings, name)
        out = []
        for line in open(path):
            key = line.split("|")[0].strip() if "|" in line and not line.lstrip().startswith("!") else ""
            if key in overrides:
                v = float(overrides.pop(key))
                lo, hi = (float(x) for x in line.split("|")[2:4])
                line = f"{key:<26}| {fit12(v)} | {fit12(min(lo, v))} | {fit12(max(hi, v))}\n"
            out.append(line)
        open(path, "w").writelines(out)
    if overrides:
        raise SystemExit(f"not in the parameter files: {', '.join(overrides)}")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("case")
    p.add_argument("name", help="calibration folder in <case>, e.g. pilot or calibration")
    p.add_argument("samples", type=int, nargs="+", help="sample numbers, 1-based, as the trials file counts them")
    p.add_argument("--ranks", type=int, default=2)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--set", action="append", default=[], metavar="NAME=VALUE",
                   help="override an unsearched parameter's default, e.g. wallErosionRate=0")
    p.add_argument("--pin", action="append", default=[], metavar="NAME=VALUE",
                   help="replace a searched parameter's calibrated value, e.g. windExposure=0.77, or add a name@domain one")
    p.add_argument("--drop", action="append", default=[], metavar="NAME",
                   help="a searched parameter left at its default and out of the run, e.g. one the build no longer has")
    p.add_argument("--forcing", help="forcing folder to rerun on, default the case's forcing_path.txt")
    p.add_argument("--extra", action="append", default=[], metavar="VAR", help="another daily-mean output variable")
    p.add_argument("--label", help="appended to each folder, sample_<n>_<label>")
    p.add_argument("--targets", help="comma-separated calibration targets to score, default the case's")
    p.add_argument("--aligned", action="store_true",
                   help="write each target's aligned simulated and observed series, scored from the calibration start")
    p.add_argument("--calibration-years", action="store_true",
                   help="run and score the calibration years only, as the search ran each trial")
    p.add_argument("--routing", help="mizuRoute namelist to route with instead of the case's mizuroute.param")
    p.add_argument("--inputs", help="summa_inputs folder to rerun on, default <case>/summa_inputs")
    p.add_argument("--massbal", help="glacierMassBalFile of balance profiles the flow model is given instead of the simulated "
                   "(acquire_balance_profile.py)")
    a = p.parse_args()
    run_dir = os.path.join(HERE, a.case)
    search = search_of(os.path.join(run_dir, a.name))
    for n in a.drop:
        if n not in search["params"]:
            raise SystemExit(f"--drop {n}: not searched in {a.name}")
        search["params"].remove(n)
    with nc4.Dataset(calibration_file(os.path.join(run_dir, a.name))) as d:
        names = [n for n in searched_names(search) if n in d.variables]
        values = {s: {n: float(d[n][s - 1]) for n in names} for s in a.samples}
    for kv in a.pin:
        k, v = kv.split("=")
        if k not in names and "@" not in k:
            raise SystemExit(f"--pin {k}: not searched in {a.name}")
        for s in a.samples:
            values[s][k] = float(v)
    for s in a.samples:
        tie_open_water(a.case, os.path.abspath(a.inputs) if a.inputs else os.path.join(run_dir, "summa_inputs"), values[s])

    def rerun(s):
        with SETUP:  # netCDF/HDF5 is not thread-safe; only the model runs overlap
            work = os.path.join(run_dir, f"{a.name}_rerun", f"sample_{s}" + (f"_{a.label}" if a.label else ""))
            pinned = work + "_settings"
            pin_settings(os.path.abspath(a.inputs) if a.inputs else os.path.join(run_dir, "summa_inputs"), pinned, values[s])
            set_defaults(pinned, dict(kv.split("=") for kv in a.set))
            with open(os.path.join(pinned, "outputControl.txt"), "a") as f:
                f.writelines(f"{v:<26}| day | mean\n" for v in OUTPUTS + a.extra)
                f.writelines(f"{v:<26}| annual\n" for v in GRIDS)
            cal0, cal1, ev0, ev1 = periods(a.case)
            if a.calibration_years:
                ev0, ev1 = cal0, cal1
            config = config_text(a.case, run_dir, pinned, work, cal0, ev1, cal0 if a.aligned else ev0, ev1,
                                 "dds", 1, 1, temperature=True, search=search, pinned=values[s],
                                 targets=a.targets.split(",") if a.targets else None).replace("write_timeseries = false", "write_timeseries = true") \
                .replace("write_Qreach = false", "write_Qreach = true")
            if a.aligned:
                config = config.replace("write_aligned = false", "write_aligned = true")
            if a.calibration_years:  # the observation files the search scored, not the held-out ones
                spec = case_spec(a.case)
                for k, f in (spec.get("eval_obs") or {}).items():
                    to = (spec.get("cal_obs") or {}).get(k) or (spec.get("mb_file") if k == "mb" else None)
                    if to:
                        config = config.replace(f'"{f}"', f'"{to}"')
            if a.massbal:
                shutil.copy(a.massbal, os.path.join(pinned, "glacierMassBal.txt"))
                config = re.sub(r'^(noahmp_table *= *".*")$', r'\1\nglacier_massbal  = "glacierMassBal.txt"', config, flags=re.M)
            if a.routing:
                routing = os.path.abspath(a.routing)
                config = re.sub(r'^namelist_path *= *".*"$', f'namelist_path = "{os.path.join(os.path.dirname(routing), "")}"', config, flags=re.M)
                config = re.sub(r'^namelist_file *= *".*"$', f'namelist_file = "{os.path.basename(routing)}"', config, flags=re.M)
            if a.forcing:
                config = re.sub(r'^forcing_path *= *".*"$', f'forcing_path  = "{os.path.join(os.path.abspath(a.forcing), "")}"',
                                config, flags=re.M)
        run_driver(work, config, pinned, a.ranks)
        print(f"sample {s}: {work}/output", flush=True)

    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        list(pool.map(rerun, a.samples))


if __name__ == "__main__":
    main()
