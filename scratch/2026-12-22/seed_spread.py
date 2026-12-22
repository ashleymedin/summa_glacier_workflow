#!/usr/bin/env python3
"""Position (0-1 of the search range) of each parameter in the balanced trial of every seed of round 16 and 16t, to set the 16-16t shift beside the seed-to-seed one.
Also lists parameters whose search limits differ between the rounds, and each pick's calibration objectives.

    seed_spread.py
"""
import contextlib, glob, io, os, sys
import netCDF4 as nc4, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../2026-12-21"))
with contextlib.redirect_stdout(io.StringIO()):
    import r16_vs_16t as T
S16 = {"wolverine_general": ["calibration_r15_noflow", "calibration_r16_s43"]}


def limits(case, name):
    with nc4.Dataset(glob.glob(os.path.join(T.GL, "runs", case, name, "output", "*_calibration.nc"))[0]) as d:
        return {v.name: (float(v.lower_bound), float(v.upper_bound)) for v in d.variables.values() if getattr(v, "sampled", 0) == 1}


for lab, (c, n, s), (ct, nt) in T.PAIRS:
    seeds = S16.get(c, ["calibration_r16", "calibration_r16_s43"])
    P = []
    for case, names in ((c, seeds), (ct, nt)):
        for f in names:
            p, size, targets, obj = T.PM.merged_picks(case, [f])
            P.append(T.params(case, *p["balanced"]))
            print(f"{lab:18s} {case}/{f} trial {p['balanced'][1]} front {size}", dict(zip(targets, np.round(obj, 3))))
    m, _, t, o = T.PM.merged_picks(c, seeds); print("   merged r16 pick", m["balanced"], "table uses", n, s)
    m, _, t, o = T.PM.merged_picks(ct, nt); print("   merged 16t pick", m["balanced"], dict(zip(t, np.round(o, 3))))
    a, b = limits(c, n), limits(ct, nt[0])
    print("   limits differ:", {k: (a[k], b[k]) for k in a if k in b and not np.allclose(a[k], b[k], rtol=1e-4)}, "| only r16:", sorted(set(a) - set(b)))
    print(f"   {'':28s} r16 s42  s43 | 16t s42  s43 | seed gap r16, 16t | gap between rounds' means")
    for k in P[0]:
        if all(k in q for q in P):
            x = [q[k][1] for q in P]
            sep = max(x[:2]) < min(x[2:]) or max(x[2:]) < min(x[:2])
            print(f"   {k:28s} {x[0]:7.2f} {x[1]:5.2f} | {x[2]:7.2f} {x[3]:5.2f} | {abs(x[0]-x[1]):5.2f} {abs(x[2]-x[3]):5.2f} | {np.mean(x[2:])-np.mean(x[:2]):+.2f} {'separate' if sep else ''}")
