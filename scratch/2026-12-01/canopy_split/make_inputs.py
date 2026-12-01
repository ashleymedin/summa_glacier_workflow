#!/usr/bin/env python3
"""slate_stream_canopy's summa_inputs with the canopy radiation and the mixed-tundra height apart:
noahmp_short (the case), clm_short, beer_short, noahmp_tall (2.0/0.2 m, the template's)."""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WF = os.path.abspath(os.path.join(HERE, "../../.."))
sys.path.insert(0, WF)
from build_cases import set_canopy_height, set_decisions

for name, srad, h in (("noahmp_short", "noah_mp", [0.5, 0.05]), ("clm_short", "CLM_2stream", [0.5, 0.05]),
                      ("beer_short", "BeersLaw", [0.5, 0.05]), ("noahmp_tall", "noah_mp", [2.0, 0.2])):
    out = os.path.join(HERE, "inputs", name)
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(os.path.join(WF, "runs/slate_stream_canopy/summa_inputs"), out, symlinks=True)
    set_decisions(out, {"canopySrad": srad})
    set_canopy_height(out, {19: h})
