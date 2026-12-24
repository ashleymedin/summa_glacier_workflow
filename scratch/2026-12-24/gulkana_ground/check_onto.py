#!/usr/bin/env python3
"""soil_permafrost.py --onto on copies of spun-up cases: every HRU's upland soil is the map's or the untouched spin-up's, by hruId: check_onto.py SCRATCH_DIR CASE ..."""
import os, shutil, subprocess, sys, netCDF4 as nc, numpy as np, yaml
W = os.path.abspath(__file__).rsplit("/scratch/", 1)[0]; sys.path.insert(0, W)
from domain_config import load_config
cases = yaml.safe_load(open(f"{W}/cases.yaml"))
def soil(p):
    with nc.Dataset(p) as d:
        g = lambda v: np.ma.filled(d[v][:], 0).reshape(d[v].shape[-2:]).astype(int); s, l, n, t = (g(v) for v in ("nSnow", "nLake", "nSoil", "domType")); T = np.ma.filled(d["mLayerTemp"][:], np.nan)
        return {(int(h), m): (t[i, m], T[s[i, m] + l[i, m]:s[i, m] + l[i, m] + n[i, m], i, m]) for i, h in enumerate(d["hruId"][:]) for m in range(t.shape[1])}
for c in sys.argv[2:]:
    i = f"{sys.argv[1]}/{c}"; shutil.copytree(f"{W}/runs/{c}/summa_inputs", i); sp = cases[c]
    t = load_config(f"{W}/domains/{sp['domain']}.yaml")["project_dir"] + "/attributes/permafrost/hru_permafrost.csv"
    out = subprocess.run([sys.executable, f"{W}/soil_permafrost.py", i, t, "--source", sp["permafrost"], "--state", "coldState_cold.nc", "--onto", "coldState.nc"], capture_output=True, text=True)
    if out.returncode: print(c, out.stderr[-300:]); continue
    perm = eval(out.stdout.split("permafrost HRUs ")[-1].split(" put")[0]); new, old, cold = (soil(p) for p in (f"{i}/coldState.nc", f"{W}/runs/{c}/summa_inputs/coldState.nc", f"{i}/coldState_cold.nc")); bad = 0
    for k, (ty, x) in new.items():
        ref = cold[k][1] if ty == 1 and k[0] in perm else old[k][1]; n = min(len(x), len(ref)); bad += not np.allclose(x[:n], ref[:n], equal_nan=True)
    print(f"{c}: permafrost HRUs {perm}, columns checked {len(new)}, wrong {bad}")
