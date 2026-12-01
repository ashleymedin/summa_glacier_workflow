#!/usr/bin/env python3
"""Each paper-1 case's summa_inputs with only the mixed tundra lowered to 0.5/0.05 m (canopy radiation still Beer's law), to inputs_height/<case>."""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WF = os.path.abspath(os.path.join(HERE, "../../.."))
sys.path.insert(0, WF)
from build_cases import set_canopy_height

for case in ("wolverine_general", "wolverine_added_10b", "gulkana_added_10b"):
    out = os.path.join(HERE, "inputs_height", case)
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(os.path.join(WF, "runs", case, "summa_inputs"), out, symlinks=True)
    set_canopy_height(out, {19: [0.5, 0.05]})
