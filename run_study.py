#!/usr/bin/env python3
"""Run a glacier basin's study end to end: the general setup and the added-data setup, each built and calibrated.

  general  the global data only (domains/<basin>_general.yaml), raw ERA5, scored on discharge and the GRACE storage anomaly
  added    the USGS surveys, stations and stakes (domains/<basin>.yaml), station-corrected ERA5, scored on discharge and the
           seasonal mass balance (and water temperature on Wolverine's evaluation)

Steps, in order (--steps picks some; the default is all of them), each for the setups --setups names (default both):

  observations  acquire_observations.py: the added YAML's `observations:` block, over forcing_period (once; both setups read it)
  domain        setup_glacier_domain.py: the general domain is seeded from the added one (seed_domain.py), then built;
                --domain-steps picks some of rasters extend hrus zonal era5 forcing coldstate
  cases         build_cases.py: the cases <basin>_general and <basin>_added_10b (the final added-data case) of cases.yaml (--cases names others)
  spinup        runs/spinup.py for each case: the first year cycled 30 times from the cold state, which becomes the cold state
  calibrate     runs/calibrate.py calibrate for each case; arguments after -- go to it
  evaluate      runs/calibrate.py evaluate for each case
  checks        check_glacier_imagery.py for each domain YAML's `imagery:` years

The observation and domain steps need the by-hand downloads of README.md first, and the cases the ERA5 of forcing_period.
A path to one domain YAML (domains/gulkana.yaml) runs that setup alone, with the cases whose domain it is.

    ./run_study.py gulkana --steps observations domain cases
    ./run_study.py gulkana --setups general --steps calibrate -- --population 32 --generations 15 --ranks 9
"""

import argparse
import os
import subprocess
import sys

import yaml

from domain_config import load_config

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = ("observations", "domain", "cases", "spinup", "calibrate", "evaluate", "checks")


def run(*args, cwd=None):
    print("\n$ " + " ".join(str(x) for x in args), flush=True)
    subprocess.run([str(x) for x in args], check=True, cwd=cwd)


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("study", help="a basin (wolverine, gulkana), or a domain YAML for one setup")
    p.add_argument("--cases-file", default=os.path.join(HERE, "cases.yaml"))
    p.add_argument("--steps", nargs="+", choices=STEPS, default=list(STEPS))
    p.add_argument("--setups", nargs="+", choices=("general", "added"), default=["general", "added"])
    p.add_argument("--domain-steps", nargs="+", help="steps of setup_glacier_domain.py")
    p.add_argument("--cases", nargs="+", help="cases to build, calibrate and evaluate; default those of the setups")
    a, extra = p.parse_known_args()
    extra = [x for x in extra if x != "--"]
    py = sys.executable

    if a.study.endswith(".yaml"):
        yamls = {"": a.study}
        stem = os.path.splitext(os.path.basename(a.study))[0]
        with open(a.cases_file) as f:
            every = yaml.safe_load(f)
        cases = a.cases or [k for k, v in every.items() if v.get("domain") == stem and "calibrate" in v]
        added = a.study
    else:
        yamls = {s: os.path.join(HERE, "domains", f"{a.study}{'_general' if s == 'general' else ''}.yaml") for s in a.setups}
        cases = a.cases or [f"{a.study}_{s}{'_10b' if s == 'added' else ''}" for s in a.setups]
        added = os.path.join(HERE, "domains", f"{a.study}.yaml")

    if "observations" in a.steps:
        run(py, os.path.join(HERE, "acquire_observations.py"), added)
    if "domain" in a.steps:
        for config in yamls.values():
            run(py, os.path.join(HERE, "setup_glacier_domain.py"), config, *(["--steps", *a.domain_steps] if a.domain_steps else []))
    if "cases" in a.steps:
        run(py, os.path.join(HERE, "build_cases.py"), a.cases_file, *cases)
    if "spinup" in a.steps:
        for case in cases:
            run(py, os.path.join(HERE, "runs", "spinup.py"), case, cwd=os.path.join(HERE, "runs"))
    for mode in ("calibrate", "evaluate"):
        if mode in a.steps:
            for case in cases:
                run(py, os.path.join(HERE, "runs", "calibrate.py"), mode, case, *extra, cwd=os.path.join(HERE, "runs"))
    if "checks" in a.steps:
        for config in yamls.values():
            im = load_config(config).get("imagery")
            if im:
                run(py, os.path.join(HERE, "check_glacier_imagery.py"), config, "--landsat", *im.get("landsat", []),
                    "--sentinel", *im.get("sentinel", []))


if __name__ == "__main__":
    main()
