#!/usr/bin/env python3
"""Mixed tundra (MODIS 19) at 0.5/0.05 m, its HRUs' forcing height 2.0 m, in the template, every domain's settings and the workflow tests."""
import glob
import os
import sys

WF = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, WF)
from build_cases import set_canopy_height

for d in sorted(glob.glob(os.path.join(WF, "tests/*/summa_inputs")) + glob.glob(os.path.join(WF, "data/domain_*/settings/SUMMA"))):
    if os.path.exists(os.path.join(d, "TBL_MPTABLE.TBL")):
        set_canopy_height(d, {19: [0.5, 0.05]})
        print(os.path.relpath(d, WF))
