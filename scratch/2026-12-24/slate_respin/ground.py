#!/usr/bin/env python3
"""Slate stream cases' upland ground, C and ice share of the soil water, before (coldState_cold.nc) and after the 30-cycle spin-up, by HRU at about 1, 3 and 10 m: ground.py [git revision of the earlier spin-up]"""
import os, subprocess, sys, tempfile; import netCDF4 as n, numpy as np
W = os.path.abspath(f"{os.path.dirname(os.path.abspath(__file__))}/../../.."); os.chdir(W); F = lambda v: np.ma.filled(v[:].astype(float), np.nan)
def prof(f):
    d = n.Dataset(f); out = {}
    def at(v, h): x = d[v]; return np.ravel(np.ma.filled(x[tuple(h if q == "hru" else 0 if q == "dom" else slice(None) for q in x.dimensions)].astype(float), np.nan))
    for h, i in enumerate(d["hruId"][:]):
        if at("domType", h)[0] != 1: continue
        ns = int(max(at("nSnow", h)[0], 0)); T, ice, liq, dz = (at(v, h)[ns:] for v in ("mLayerTemp", "mLayerVolFracIce", "mLayerVolFracLiq", "mLayerDepth")); k = np.isfinite(T) & (T > 100) & (T < 400) & (dz > 0) & (dz < 1e3); T, ice, liq, dz = T[k] - 273.15, ice[k], liq[k], dz[k]
        z = np.cumsum(dz) - dz / 2; out[int(i)] = [(z[q], T[q], ice[q] / max(ice[q] + liq[q], 1e-9)) for q in (int(np.argmin(abs(z - x))) for x in (1, 3, 10))]
    return out
for c in ("slate_added_stream", "slate_added_stream_valley", "slate_general_stream", "slate_general_stream_valley"):
    i = f"runs/{c}/summa_inputs"; S = [("mapped", f"{i}/coldState_cold.nc"), ("spun up", f"{i}/coldState.nc")]
    if len(sys.argv) > 1:
        t = tempfile.NamedTemporaryFile(suffix=".nc", delete=False); r = subprocess.run(["git", "show", f"{sys.argv[1]}:{i}/coldState.nc"], stdout=t, stderr=subprocess.DEVNULL); t.close(); S[1:1] = [("earlier", t.name)] if r.returncode == 0 else []
    print("==", c); z = n.Dataset(f"{i}/attributes.nc")["elevation"][:].round().astype(int).tolist(); print("  elevation", z)
    for l, f in S:
        P = prof(f); print(f"  {l:8s}", " | ".join(f"{np.mean([p[q][0] for p in P.values()]):.1f} m " + " ".join(f"{p[q][1]:5.1f}/{p[q][2]:.1f}" for p in P.values()) for q in range(3)))
