#!/usr/bin/env python3
"""A stream case with a thinner upland soil: the lowest soil layers of every land HRU's upland become thermal-only bedrock in the cold state, so recharge leaves from the new base; the layers' heat stays, their water goes: build.py <parent case> <new case> <soil layers kept> <trial folder>. Adds the case to cases.yaml after its parent."""
import os, re, shutil, sys
import netCDF4 as nc, numpy as np
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")); par, case, keep, trial = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
P, D = f"{W}/runs/{par}", f"{W}/runs/{case}"; os.makedirs(D, exist_ok=True); shutil.rmtree(D + "/summa_inputs", ignore_errors=True); shutil.copytree(P + "/summa_inputs", D + "/summa_inputs")
for f in ("topology.nc", "mizuroute.param"): shutil.copy(f"{P}/{f}", D)
for l in ("forcing", trial):
    if not os.path.lexists(f"{D}/{l}"): os.symlink(os.path.relpath(os.path.realpath(f"{P}/{l}"), D), f"{D}/{l}")
with nc.Dataset(D + "/summa_inputs/attributes.nc") as a: ids = a["hruId"][:][a["streamSegId"][:] <= 0]
with nc.Dataset(D + "/summa_inputs/coldState.nc", "a") as c:
    land = np.where(np.isin(c["hruId"][:], ids))[0]  # the cold state may hold the HRUs in another order
    ns, nb = c["nSoil"][:], c["nBedrock"][:]; print("nBedrock", c["nBedrock"].dimensions, nb[:].tolist())
    for h in land:
        n0 = int(sum(c[k][h, 0] for k in ("nSnow", "nLake") if k in c.variables)); soil = int(ns[h, 0] - nb[h, 0]); assert soil > keep; z = c["mLayerDepth"][n0:n0 + keep, h, 0].sum()
        for v in ("mLayerVolFracLiq", "mLayerVolFracIce", "mLayerMatricHead"):
            o = n0 if c[v].dimensions[0] == "midToto" else 0; b = c[v][o + soil, h, 0]
            for k in range(keep, soil): c[v][o + k, h, 0] = b
        nb[h, 0] = ns[h, 0] - keep
    c["nBedrock"][:] = nb; print(f"{case}: soil {z:.2f} m, nBedrock now", nb.tolist())
y = open(W + "/cases.yaml").read()
if f"\n{case}:" not in y:
    m = re.search(rf"(?ms)^{par}:\n.*?(?=^\S|\Z)", y); b = m.group(0).rstrip("\n").replace(f"{par}:", f"{case}:", 1).replace(f"runs/{par}\n", f"runs/{case}\n", 1)
    open(W + "/cases.yaml", "w").write(y[:m.end()].rstrip("\n") + f"\n\n# test, built by scratch/2026-12-22/soil_depth/build.py, not build_cases.py: {par} with {z:.1f} m of upland soil\n{b}\n\n" + y[m.end():])
