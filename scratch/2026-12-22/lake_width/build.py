#!/usr/bin/env python3
"""A stream case with a wider reach and/or another depth of its lake, nothing else changed: build.py <parent case> <new case> <width factor> <lake depth m or -> <trial folder>.
Scales the stream HRU's area, its domain areas and mizuRoute's wscale; the lake is the wetland domain of the largest wetlandMinDepth. Adds the case to cases.yaml after its parent."""
import os, re, shutil, sys
import netCDF4 as nc, numpy as np
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")); par, case, f, dep, trial = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4], sys.argv[5]
P, D = f"{W}/runs/{par}", f"{W}/runs/{case}"; os.makedirs(D, exist_ok=True); shutil.rmtree(D + "/summa_inputs", ignore_errors=True); shutil.copytree(P + "/summa_inputs", D + "/summa_inputs"); shutil.copy(P + "/topology.nc", D)
for l in ("forcing", trial):
    if not os.path.lexists(f"{D}/{l}"): os.symlink(f"../{par}/{l}", f"{D}/{l}")
with nc.Dataset(D + "/summa_inputs/attributes.nc", "a") as a: r = np.where(a["streamSegId"][:] > 0)[0]; a["HRUarea"][r] = a["HRUarea"][r] * f; ids = set(a["hruId"][r].tolist()); add = float(a["HRUarea"][r].sum() * (1 - 1 / f))
with nc.Dataset(D + "/summa_inputs/coldState.nc", "a") as c:
    q = np.where(np.isin(c["hruId"][:], list(ids)))[0]; x = c["DOMarea"][:]; x[0, q] = x[0, q] * f; c["DOMarea"][:] = x
s, n = re.subn(r"(?m)^(\s*wscale\s*=\s*)(\S+)", lambda m: f"{m.group(1)}{float(m.group(2)) * f:.6g}", open(P + "/mizuroute.param").read()); assert n == 1; open(D + "/mizuroute.param", "w").write(s)
if dep != "-":
    with nc.Dataset(D + "/summa_inputs/trialParams.nc", "a") as t: z = t["wetlandMinDepth"][:]; old = z.max(); z[z == old] = float(dep); t["wetlandMinDepth"][:] = z; print("lake depth", old, "to", dep)
y = open(W + "/cases.yaml").read()
if f"\n{case}:" not in y:
    m = re.search(rf"(?ms)^{par}:\n.*?(?=^\S|\Z)", y); b = m.group(0).rstrip("\n").replace(f"{par}:", f"{case}:", 1).replace(f"runs/{par}\n", f"runs/{case}\n", 1)
    y = y[:m.end()].rstrip("\n") + f"\n\n# test, built by scratch/2026-12-22/lake_width/build.py, not build_cases.py: {par} with the reach {f:g} times as wide and the lake's depth {dep}\n{b}\n\n" + y[m.end():]
    open(W + "/cases.yaml", "w").write(y)
print(case, "width x", f, "stream HRU +", round(add), "m2")
