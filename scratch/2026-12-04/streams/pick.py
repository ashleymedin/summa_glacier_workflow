#!/usr/bin/env python3
"""picks.txt for the stream searches: each added case's balanced member (post_merge.py's span rule) of round 12's merged two-seed front."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "2026-11-23", "r8"))
os.chdir(os.path.join(HERE, "..", "..", "..", "runs"))
from post_merge import merged_picks  # noqa: E402

lines = []
for case in ("wolverine_added_10b", "gulkana_added_10b"):
    (_, (name, trial), _), size, (kge, mb) = merged_picks(case, ["calibration_r12", "calibration_r12_s43"], "span")
    lines.append(f"{case} {name}:{trial}")
    print(f"{case}: balanced {name}:{trial} of a merged front of {size} (KGE {kge:.3f}, MB RMSE {mb:.0f})")
open(os.path.join(HERE, "picks.txt"), "w").write("\n".join(lines) + "\n")
