#!/usr/bin/env python3
"""Balanced pick of each finished 17 and 17t search (both seeds' merged front, and each seed's own): scores, held-out scores and every searched parameter; * within 2% of a limit.

    table.py > table.txt
"""
import glob, os, sys
import pandas as pd
W = os.path.abspath(__file__).rsplit("/scratch/", 1)[0]
sys.path.insert(0, os.path.join(W, "runs"))
import post_merge as pm  # noqa: E402
src = open(os.path.join(W, "scratch/2026-12-21/r16_vs_16t.py")).read().split("def fmt")[0].replace("os.path.abspath(__file__)", repr(os.path.join(W, "scratch/2026-12-21/x")))
r = {}; exec(src, r)
SETS = [(c, ["calibration_r17", "calibration_r17_s43"]) for c in ("wolverine_added_10b", "wolverine_general", "gulkana_added_10b", "gulkana_general", "lemon_grus_snow", "lemon_general_grus")] \
     + [("gulkana_added_10b", ["calibration_r17b", "calibration_r17b_s43"])] \
     + [(c, ["onestage_17t", "onestage_s43_17t"]) for c in ("wolverine_delta_trib", "wolverine_general_trib", "gulkana_stream", "gulkana_general_stream", "lemon_stream_trib", "lemon_general_trib")]
for c, names in SETS:
    done = [n for n in names if os.path.exists(f"{W}/runs/{c}/{n}_evaluation/evaluation.csv")]
    col = {}
    for tag, ns in ([("merged", done)] if len(done) > 1 else []) + [(n, [n]) for n in done]:
        f, s = pm.merged_picks(c, ns)[0]["balanced"]
        e = pd.read_csv(f"{W}/runs/{c}/{f}_evaluation/evaluation.csv").set_index("sample")
        v = {k: f"{x:.3g}" for k, x in (e.loc[s].items() if s in e.index else [])}
        v.update({k: f"{x:.3g}{'*' if q < .02 or q > .98 else ''}" for k, (x, q) in r["params"](c, f, s).items()})
        col[f"{tag}: {s}" + (" s43" if "s43" in f and tag == "merged" else "")] = v
    if col: print(f"\n== {c}\n" + pd.DataFrame(col).fillna("--").to_string())
