#!/usr/bin/env python3
"""Matanuska's spun-up state by HRU and domain against the cold state, and the change over the last cycle: check.py"""
import os
import netCDF4 as n, numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../runs"))
np.set_printoptions(linewidth=220, precision=2, suppress=True)
def rd(f):
    d = n.Dataset(f); d.set_auto_mask(False); return {k: v[:] for k, v in d.variables.items()}
for c in ("matanuska_general_valley", "matanuska_general_stream_valley"):
    a, p, b = rd(f"{c}/summa_inputs/coldState_cold.nc"), rd(f"{c}/spinup/cycle_1.nc"), rd(f"{c}/summa_inputs/coldState.nc")
    at = n.Dataset(f"{c}/summa_inputs/attributes.nc"); at.set_auto_mask(False)
    el = at["elevation"][:]
    print("==", c, "bad values:", [k for k in b if b[k].dtype.kind == "f" and np.isnan(b[k]).any()], [k for k in at.variables if "ype" in k or "DOM" in k][:12])
    print("hru elev dom nSnow nLake nSoil nGlce | SWE cold->spun | T top,mid,bottom of soil/ice, cold bottom | last-cycle dT max | ice frac by layer | aquifer")
    for h in range(len(el)):
        for m in range(b["nSoil"].shape[-1]):
            s, l, so, g = (int(max(np.reshape(b[k], (-1, b[k].shape[-1]) )[h, m] , 0)) for k in ("nSnow", "nLake", "nSoil", "nGlce"))
            if so + g + l == 0: continue
            sp = int(max(p["nSnow"].reshape(-1, p["nSnow"].shape[-1])[h, m], 0)); sa = int(max(a["nSnow"].reshape(-1, a["nSnow"].shape[-1])[h, m], 0)); N = l + so + g
            T, Tp, Ta = b["mLayerTemp"][s:s+N, h, m] - 273.15, p["mLayerTemp"][sp:sp+N, h, m] - 273.15, a["mLayerTemp"][sa:sa+N, h, m] - 273.15
            print(h, round(float(el[h])), m, s, l, so, g, "| %.0f" % b["scalarSWE"][0, h, m], "|", T[[0, N//2, -1]], "%.2f" % Ta[-1], "| %.2f" % np.abs(T - Tp).max(), "|", b["mLayerVolFracIce"][s:s+N, h, m], "| %.2f" % b["scalarAquiferStorage"][0, h, m])
