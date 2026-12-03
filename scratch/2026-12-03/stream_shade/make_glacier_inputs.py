#!/usr/bin/env python3
"""The four glacier stream cases' summa_inputs (the permafrost start, spun) with the map shade, to inputs_<case>/ here.
A general case takes its parent domain's reach shade (the same reach), copied into its own project's attributes."""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WF = os.path.abspath(os.path.join(HERE, "../../.."))
sys.path.insert(0, WF)
from build_cases import stream_shade_params
from domain_config import load_config

CASES = {"wolverine_stream_delta": ("wolverine", "wolverine"), "gulkana_stream": ("gulkana", "gulkana"),
         "wolverine_general_stream": ("wolverine", "wolverine_general"), "gulkana_general_stream": ("gulkana", "gulkana_general")}
for case, (src, dom) in CASES.items():
    c, g = (load_config(os.path.join(WF, "domains", f"{d}.yaml")) for d in (src, dom))
    if src != dom:
        shutil.copy(os.path.join(WF, c["project_dir"], "attributes", "stream_shade.json"),
                    os.path.join(WF, g["project_dir"], "attributes", "stream_shade.json"))
    out = os.path.join(HERE, f"inputs_{case}")
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(os.path.join(WF, "runs", case, "summa_inputs"), out)
    stream_shade_params(out, g)
