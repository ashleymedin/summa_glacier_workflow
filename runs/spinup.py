#!/usr/bin/env python3
"""Spin a built case up to a thermal equilibrium: the year before its calibrate start is cycled N times (30 by default)
from the cold state, each cycle restarting from the last restart file, and the final state replaces summa_inputs/coldState.nc.

The glacier ice, debris, soil and canopy all start from the cold state's values and settle over the cycles. Each cycle
starts snow-free, so an accumulation zone does not pile up the snow of every cycle; the result keeps the snow of the last
cycle only. The glacier ice layers keep their depths and the ice that melts is counted in the area-change mass, so no ice
is lost over the cycles either. The geometry is the built one throughout: each cycle starts with the glacier area last updated at its end, so the flow model
never runs, and the result has no update date, so the simulation updates the area at the end of its first year as from
the cold state. The accumulated area-change mass is zeroed in the result. The cold state it started from is kept as coldState_cold.nc and
a rerun starts from it again. In a case with a `permafrost` key the upland soil of the permafrost HRUs is not spun up: the
result takes it from the maps again (soil_permafrost.py --onto). Needs summa's serial TOML executable (bin/summa_sundials_mizuroute.exe).

    ./spinup.py gulkana_added
    ./spinup.py wolverine_general --years 40
    ./spinup.py gulkana_wolverine_testcases   # a test case (no calibrate dates): its cases.yaml dest, its first forcing year cycled
"""

import argparse
import datetime
import glob
import os
import re
import shutil
import subprocess
import sys

import netCDF4 as nc4
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from domain_config import load_config
from calibrate import GLACIER, HERE, SUMMA_DIR, case_spec, config_text, periods


def set_update_day(path, julday):
    """updateJulDay, SUMMA's day of the last glacier area update, in a state file; -9999 (missing) means none yet."""
    with nc4.Dataset(path, "r+") as d:
        if "updateJulDay" not in d.variables:
            d.createVariable("updateJulDay", "f8", ("scalarv", "gru"))
        d["updateJulDay"][:] = julday


LAYER_VARS = ("mLayerTemp", "mLayerVolFracIce", "mLayerVolFracLiq", "mLayerVolFracWat", "mLayerEnthalpy", "mLayerDepth",
              "mLayerHeight")
SNOW_SCALARS = ("scalarSWE", "scalarSnowDepth", "scalarSfcMeltPond")


def drop_snow(path):
    """Remove the snow layers of a state file so the next cycle starts snow-free; soil, debris and glacier layers are kept."""
    with nc4.Dataset(path, "r+") as d:
        d.set_auto_mask(False)
        n_snow = np.maximum(d["nSnow"][:], 0)  # an absent domain holds the fill value
        n_rest = sum(np.maximum(d[v][:], 0) for v in ("nLake", "nSoil", "nGlce"))
        for name in LAYER_VARS + ("iLayerHeight",):
            v = d[name]
            x = v[:]
            fill = getattr(v, "_FillValue", nc4.default_fillvals["f8"])
            for h, m in zip(*np.nonzero(n_snow)):
                s, n = n_snow[h, m], n_rest[h, m] + (name == "iLayerHeight")  # interfaces are one more than layers
                x[:n, h, m] = x[s:s + n, h, m].copy()
                x[n:, h, m] = fill
            v[:] = x
        for name in SNOW_SCALARS:
            if name in d.variables:  # a restart may not carry the melt pond
                d[name][:] = 0.0
        d["nSnow"][:] = 0


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter,
                                epilog=__doc__)
    p.add_argument("case", help="run folder, e.g. gulkana_added")
    p.add_argument("--years", type=int, default=30, help="cycles of the spin-up year")
    p.add_argument("--start", help="first day of the spin-up year, YYYY-MM-DD; default the year before the calibrate start, "
                                   "or the first forcing month of a case without one")
    a = p.parse_args()
    run_dir = os.path.join(HERE, a.case)
    if not os.path.isdir(run_dir):  # a test case lives at its cases.yaml dest
        run_dir = os.path.normpath(os.path.join(GLACIER, case_spec(a.case)["dest"]))
    settings = os.path.join(run_dir, "summa_inputs")
    work = os.path.join(run_dir, "spinup")
    if a.start:
        start = datetime.date.fromisoformat(a.start)
        cal0 = start.replace(year=start.year + 1)
    elif "calibrate" not in case_spec(a.case):
        start = datetime.date.fromisoformat(f"{case_spec(a.case)['first_month']}-01")
        cal0 = start.replace(year=start.year + 1)
    else:
        cal0 = datetime.date.fromisoformat(periods(a.case)[0])
        start = cal0.replace(year=cal0.year - 1)
    end = cal0 - datetime.timedelta(days=1)
    config = config_text(a.case, run_dir, settings, work, str(start), str(end), str(start), str(end), "dds", 1, 1, temperature=False)
    config = config[:config.index("\n[calibration]")]
    config = re.sub(r"^use_mizuroute .*", "use_mizuroute    = false", config, flags=re.M)
    cold = os.path.join(settings, "coldState_cold.nc")
    if not os.path.exists(cold):
        shutil.copy(os.path.join(settings, "coldState.nc"), cold)
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(os.path.join(work, "output"))
    os.makedirs(os.path.join(work, "state"))
    with open(os.path.join(work, "config.toml"), "w") as f:
        f.write(config)
    exe = os.path.join(SUMMA_DIR, "bin", "summa_sundials_mizuroute.exe")
    cal0_jd = 2440588.0 + (cal0 - datetime.date(1970, 1, 1)).days  # SUMMA's julian day at 00:00, a cycle's end
    current = cold
    for k in range(1, a.years + 1):
        for d in glob.glob(os.path.join(work, "state", "*")) + glob.glob(os.path.join(work, "output", "*")):
            os.remove(d)
        shutil.copy(current, os.path.join(work, "state", "coldState.nc"))
        if k > 1:
            drop_snow(os.path.join(work, "state", "coldState.nc"))
        set_update_day(os.path.join(work, "state", "coldState.nc"), cal0_jd)
        with open(os.path.join(work, "run.log"), "w") as log:
            status = subprocess.run([exe, "-c", os.path.join(work, "config.toml"), "-r", "e"], cwd=work,
                                    stdout=log, stderr=subprocess.STDOUT).returncode
        restarts = sorted(glob.glob(os.path.join(work, "state", "*restart*.nc")) + glob.glob(os.path.join(work, "output", "*restart*.nc")))
        if status or not restarts:
            raise SystemExit(f"spin-up cycle {k} of {a.case} failed ({status}); see {work}/run.log")
        current = os.path.join(work, f"cycle_{k % 2}.nc")
        shutil.copy(restarts[-1], current)
        print(f"{a.case}: cycle {k}/{a.years}", flush=True)
    set_update_day(current, -9999.0)
    with nc4.Dataset(current, "r+") as d:
        v = d["glacMass4AreaChange"]
        x = np.ma.filled(v[:], 0.0)
        v[:] = np.where(np.abs(x) > 1e30, x, 0.0)
    shutil.copy(current, os.path.join(settings, "coldState.nc"))
    spec = case_spec(a.case)
    if "permafrost" in spec:
        project = load_config(os.path.join(GLACIER, "domains", f"{spec['domain']}.yaml"))["project_dir"]
        subprocess.run([sys.executable, os.path.join(GLACIER, "soil_permafrost.py"), settings,
                        os.path.join(project, "attributes", "permafrost", "hru_permafrost.csv"), "--source", spec["permafrost"],
                        "--frac", str(spec.get("permafrost_frac", 0.9)), "--state", "coldState_cold.nc", "--onto", "coldState.nc"],
                       check=True)
    print(f"{a.case}: spun up over {a.years} cycles of {start} to {end}; cold state kept as {cold}")


if __name__ == "__main__":
    main()
