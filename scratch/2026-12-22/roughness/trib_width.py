#!/usr/bin/env python3
"""wolverine_stream_trib with the gauge's reach at its measured width and the tributary as it was, each reach's width in the topology (needs the channel-roughness build): trib_width.py <factor>."""
import os, re, shutil, sys
import netCDF4 as nc, numpy as np
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")); f = float(sys.argv[1]); par, case = "wolverine_stream_trib", "wolverine_stream_trib_w"; P, D = f"{W}/runs/{par}", f"{W}/runs/{case}"
os.makedirs(D, exist_ok=True); shutil.rmtree(D + "/summa_inputs", ignore_errors=True); shutil.copytree(P + "/summa_inputs", D + "/summa_inputs"); [shutil.copy(f"{P}/{x}", D) for x in ("topology.nc", "mizuroute.param")]
for l in ("forcing", "onestage_s43"):
    if not os.path.lexists(f"{D}/{l}"): os.symlink(os.path.relpath(os.path.realpath(f"{P}/{l}"), D), f"{D}/{l}")
w = float(re.search(r"wscale\s*=\s*(\S+)", open(D + "/mizuroute.param").read()).group(1))
with nc.Dataset(D + "/topology.nc", "a") as t:
    seg, down, A = t["segId"][:], t["downSegId"][:], {int(s): float(t["area"][:][t["hruToSegId"][:] == s].sum()) for s in t["segId"][:]}
    tot = np.array([A[int(s)] + sum(A[int(u)] for u, d in zip(seg, down) if d == s) for s in seg]); g = down <= 0; x = w * np.sqrt(tot) * np.where(g, f, 1); v = t.createVariable("width", "f8", t["length"].dimensions); v.units = "m"; v[:] = x; print("widths", x, "segments", seg.tolist()); gs = int(seg[g][0])
with nc.Dataset(D + "/summa_inputs/attributes.nc", "a") as a: r = np.where(a["streamSegId"][:] == gs)[0]; a["HRUarea"][r] = a["HRUarea"][r] * f; ids = a["hruId"][:][r]
with nc.Dataset(D + "/summa_inputs/coldState.nc", "a") as c: q = np.where(np.isin(c["hruId"][:], ids))[0]; y = c["DOMarea"][:]; y[0, q] = y[0, q] * f; c["DOMarea"][:] = y; print("hru rows", r, q)
s = open(W + "/cases.yaml").read()
if f"\n{case}:" not in s:
    m = re.search(rf"(?ms)^{par}:\n.*?(?=^\S|\Z)", s); b = m.group(0).rstrip("\n").replace(f"{par}:", f"{case}:", 1).replace(f"runs/{par}\n", f"runs/{case}\n", 1); open(W + "/cases.yaml", "w").write(s[:m.end()].rstrip("\n") + f"\n\n# test, built by scratch/2026-12-22/roughness/trib_width.py, not build_cases.py: {par} with the gauge's reach at its measured width, on the channel-roughness build\n{b}\n\n" + s[m.end():])
