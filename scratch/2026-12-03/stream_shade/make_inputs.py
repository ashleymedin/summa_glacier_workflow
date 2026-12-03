#!/usr/bin/env python3
"""slate_stream_org_ir's and slate_stream_org_pf's summa_inputs with the map shade (build_cases.stream_shade_params), to inputs_<case>/ here."""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WF = os.path.abspath(os.path.join(HERE, "../../.."))
sys.path.insert(0, WF)
from build_cases import stream_shade_params
from domain_config import load_config

c = load_config(os.path.join(WF, "domains", "slate_creek.yaml"))
for case in ("slate_stream_org_ir", "slate_stream_org_pf"):
    out = os.path.join(HERE, f"inputs_{case.split('_')[-1]}")
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(os.path.join(WF, "runs", case, "summa_inputs"), out)
    stream_shade_params(out, c)
