#!/usr/bin/env python3
"""Each paper-1 case's summa_inputs, copied to inputs/<case> with the canopy fix: two-stream canopy radiation and mixed tundra 0.5/0.05 m."""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WF = os.path.abspath(os.path.join(HERE, "../../.."))
sys.path.insert(0, WF)
from build_cases import set_canopy_height, set_decisions

for case in ("wolverine_general", "wolverine_added_10b", "gulkana_general", "gulkana_added_10b"):
    out = os.path.join(HERE, "inputs", case)
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(os.path.join(WF, "runs", case, "summa_inputs"), out, symlinks=True)
    set_decisions(out, {"canopySrad": "noah_mp"})
    set_canopy_height(out, {19: [0.5, 0.05]})
    print(out)
