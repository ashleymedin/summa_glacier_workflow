#!/usr/bin/env python3
"""Puts the widths measured at the gauges into the Wolverine and Lemon stream cases in place: stream HRU and domain areas, wscale, and each reach's Manning n at that width: apply.py. Refuses a case already at its width."""
import os, re, sys
import netCDF4 as nc, numpy as np
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")); sys.path.insert(0, W)
from reach_roughness import set_reach_roughness
CASES = {"wolverine_stream_delta": (2.3, 2.167e-07, "usgs:15236900", None), "wolverine_general_stream": (2.3, 2.167e-07, "usgs:15236900", None),
         "lemon_stream_grus": (1.3, 1.692e-07, "usgs:15052000", 3), "lemon_general_stream": (1.3, 1.692e-07, "usgs:15052000", 3)}
OLD = {"wolverine_stream_delta": 0.00101793, "wolverine_general_stream": 0.00101277, "lemon_stream_grus": 0.00221, "lemon_general_stream": 0.00221}
for case, (f, ref, gauge, seg) in CASES.items():
    D = f"{W}/runs/{case}"; p = D + "/mizuroute.param"; s = open(p).read(); w = float(re.search(r"(?m)^\s*wscale\s*=\s*(\S+)", s).group(1))
    if abs(w / OLD[case] - 1) > 1e-6: print(case, "wscale is", w, "already changed, skipped"); continue
    with nc.Dataset(D + "/summa_inputs/attributes.nc", "a") as a: r = np.where(a["streamSegId"][:] > 0)[0]; ids = a["hruId"][:][r]; a["HRUarea"][r] = a["HRUarea"][:][r] * f; h = dict(zip(ids.tolist(), a["HRUarea"][:][r].tolist()))
    for c in ("coldState.nc", "coldState_cold.nc"):
        with nc.Dataset(f"{D}/summa_inputs/{c}", "a") as d: q = np.where(np.isin(d["hruId"][:], ids))[0]; x = d["DOMarea"][:]; x[0, q] = x[0, q] * f; d["DOMarea"][:] = x; print(case, c, "domain/HRU area", [round(float(np.ma.filled(x[0, k], 0)[np.ma.filled(x[0, k], 0) > 0].sum() / h[int(d["hruId"][k])]), 3) for k in q])
    open(p, "w").write(re.sub(r"(?m)^(\s*wscale\s*=\s*)\S+", lambda m: f"{m.group(1)}{w * f:.6g}", s))
    print(case, "wscale", w, "->", round(w * f, 7), "stream HRU m2", {k: round(v) for k, v in h.items()}, "n", [(i, round(float(n), 3), round(float(y), 2)) for i, n, y in set_reach_roughness(D + "/topology.nc", p, ref, gauge, seg)[2]])
