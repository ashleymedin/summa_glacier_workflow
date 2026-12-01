#!/usr/bin/env python3
"""slate_stream_short's summa_inputs with streamShadeFrac in localParamInfo.txt (SUMMA branch stream-shade), to inputs/ here."""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(HERE, "inputs")
shutil.rmtree(out, ignore_errors=True)
shutil.copytree(os.path.join(HERE, "../../../runs/slate_stream_short/summa_inputs"), out)
with open(os.path.join(out, "localParamInfo.txt"), "a") as f:
    f.write(f"{'streamShadeFrac':<26}|       0.0000 |       0.0000 |       1.0000\n")
