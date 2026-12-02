#!/usr/bin/env python3
"""Start the upland soil near saturation (permafrost is ice-rich): coldState.nc's upland matric head set so total water is
--frac of each layer's theta_sat (check_icond takes soil water from the head, through van Genuchten).

    ./soil_ice_rich.py runs/slate_stream_org/summa_inputs --frac 0.9
"""
import argparse, os
import netCDF4 as nc4
import numpy as np
p = argparse.ArgumentParser(); p.add_argument("inputs"); p.add_argument("--frac", type=float, default=0.9); a = p.parse_args()
with nc4.Dataset(os.path.join(a.inputs, "trialParams.nc")) as t:
    par = {v: np.asarray(t[v][:]) for v in ("theta_sat", "theta_res", "vGn_alpha", "vGn_n")}  # (dom, depth, hru) or (dom, hru)
with nc4.Dataset(os.path.join(a.inputs, "coldState.nc"), "a") as c:
    dom_type = np.asarray(c["domType"][:]).reshape(c["domType"].shape[-2:]).astype(int)  # (hru, dom)
    n_soil = np.asarray(c["nSoil"][:]).reshape(c["nSoil"].shape[-2:]).astype(int)
    n_snow = np.asarray(c["nSnow"][:]).reshape(c["nSnow"].shape[-2:]).astype(int)
    head, liq = c["mLayerMatricHead"][:], c["mLayerVolFracLiq"][:]  # head (midSoil, hru, dom), liq (midToto, hru, dom)
    for h, d in zip(*np.nonzero(dom_type == 1)):
        n = n_soil[h, d]
        v = {k: (x[d, :n, h] if x.ndim == 3 else np.full(n, x[d, h])) for k, x in par.items()}
        m = 1 - 1 / v["vGn_n"]
        rel = (a.frac * v["theta_sat"] - v["theta_res"]) / (v["theta_sat"] - v["theta_res"])
        head[:n, h, d] = -((rel ** (-1 / m) - 1) ** (1 / v["vGn_n"])) / np.abs(v["vGn_alpha"])
        liq[n_snow[h, d]:n_snow[h, d] + n, h, d] = a.frac * v["theta_sat"]
    c["mLayerMatricHead"][:], c["mLayerVolFracLiq"][:] = head, liq
    print(f"{a.inputs}/coldState.nc: upland soil water at {a.frac} of theta_sat, HRU 5 head (m):", head[:n_soil[4, 0], 4, 0].round(3))
