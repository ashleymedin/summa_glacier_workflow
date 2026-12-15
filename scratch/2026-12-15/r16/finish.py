#!/usr/bin/env python3
"""After r16 run.sh: Table 4's values and the three glacier.tex figures from round 16's balanced trials, into scratch (table4_r16.txt, figs_r16/), not over the paper's.

    finish.py
"""
import importlib.util, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
GL = os.path.abspath(os.path.join(HERE, "../../.."))
RUNS = os.path.join(GL, "runs")
spec = importlib.util.spec_from_file_location("pm", os.path.join(GL, "scratch/2026-12-10/r15/post_merge.py")); pm = importlib.util.module_from_spec(spec); spec.loader.exec_module(pm)
PY = "/Users/amedin/miniconda3/envs/glacier/bin/python"
cases = ["wolverine_general", "gulkana_general", "wolverine_added_10b", "gulkana_added_10b"]
bal = {}
for c in cases:
    n1 = "calibration_r15_noflow" if c == "wolverine_general" else "calibration_r16"
    p, size, targets, obj = pm.merged_picks(c, [n1, "calibration_r16_s43"])
    bal[c] = p["balanced"]
    print(c, "balanced", p["balanced"], "front", size, targets, [round(float(v), 3) for v in obj])
out = subprocess.run([PY, os.path.join(GL, "scratch/2026-11-26/paper1r10/table4.py")] + [f"{c}:{bal[c][0]}:{bal[c][1]}" for c in cases], capture_output=True, text=True).stdout
open(os.path.join(HERE, "table4_r16.txt"), "w").write(out); print(out)
F = os.path.join(HERE, "figs_r16"); os.makedirs(F, exist_ok=True)
rr = lambda c: f"{c}:{bal[c][0]}_rerun:{bal[c][1]}"  # noqa: E731
al = lambda c: f"runs/{c}/{bal[c][0]}_rerun/sample_{bal[c][1]}_aligned:{bal[c][1]}"  # noqa: E731
run = lambda *a: print(subprocess.run([PY, *a], cwd=GL, capture_output=True, text=True).stdout[-300:])  # noqa: E731
run("plot_setup_runs.py", "wolverine", f"{F}/wolverine_best.pdf", "short:1", rr("wolverine_added_10b") + ":added", rr("wolverine_general") + ":general")
run("plot_setup_runs.py", "gulkana", f"{F}/gulkana_best.pdf", "short:1", rr("gulkana_added_10b") + ":added", rr("gulkana_general") + ":general")
run("plot_glacier_end.py", f"{F}/glacier_end.pdf", "wolverine:general:" + al("wolverine_general"), "wolverine:added:" + al("wolverine_added_10b"),
    "gulkana:general:" + al("gulkana_general"), "gulkana:added:" + al("gulkana_added_10b"))
