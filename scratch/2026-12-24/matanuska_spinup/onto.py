#!/usr/bin/env python3
"""After the map start is put back: which HRUs' upland soil and which other values differ from the full spin-up: onto.py"""
import os
import netCDF4 as n, numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../runs"))
for c in ("matanuska_general_valley", "matanuska_general_stream_valley"):
    a, b, m = (n.Dataset(f"{c}/summa_inputs/{f}") for f in ("coldState_spunup.nc", "coldState.nc", "coldState_cold.nc"))
    for d in (a, b, m): d.set_auto_mask(False)
    diff = {}
    for v in a.variables:
        x, y = a[v][:], b[v][:]
        q = (x != y) & ~((x != x) & (y != y)) if x.dtype.kind == "f" else x != y
        if q.any(): diff[v] = sorted({tuple(int(k) for k in t[-2:]) for t in np.argwhere(q)})
    print("==", c); [print("  ", v, "hru index", sorted({h for h, _ in s}), "dom", sorted({d for _, d in s})) for v, s in diff.items()]
    for h in sorted({h for s in diff.values() for h, _ in s}):
        s = int(b["nSnow"][h, 0]); N = int(b["nSoil"][h, 0]); z = np.cumsum(b["mLayerDepth"][s:s+N, h, 0])
        print("  HRU", int(b["hruId"][h]), "bottom", np.round(z[-1], 1), "m T", np.round(b["mLayerTemp"][s:s+N, h, 0] - 273.16, 1), "was", np.round(a["mLayerTemp"][s:s+N, h, 0] - 273.16, 1))
