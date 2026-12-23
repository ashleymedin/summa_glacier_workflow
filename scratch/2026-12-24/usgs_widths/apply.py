#!/usr/bin/env python3
"""Sets the stream cases' reach at the gauge to the USGS width at mean flow (compare.txt), the reaches above by the square root of
their area: stream HRU and domain areas, wscale and Manning n, in place, and cases.yaml: apply.py <basin> ... The tributary cases are rebuilt from these
(scratch/2026-12-23/tributary/build.sh). Untracked originals are kept in before/."""
import os, re, shutil, sys
import netCDF4 as nc, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + "/../../.."); sys.path.insert(0, W)
from reach_roughness import set_reach_roughness
#        width m, ref_runoff, gauge, the reach at the gauge, cases, tributary cases
BASINS = {"wolverine": (15.3, 2.167e-07, "usgs:15236900", None, ["wolverine_stream_delta", "wolverine_general_stream"], ["wolverine_delta_trib", "wolverine_general_trib"]),
          "gulkana": (9.3, 7.475e-08, "usgs:15478040", None, ["gulkana_stream", "gulkana_general_stream"], []),
          "lemon": (15.9, 1.692e-07, "usgs:15052000", 3, ["lemon_stream_grus", "lemon_general_stream"], ["lemon_stream_trib", "lemon_general_trib"]),
          "slate": (10.5, 1.207e-08, "usgs:15564879", None, ["slate_added_stream", "slate_general_stream", "slate_added_stream_valley", "slate_general_stream_valley"], []),
          "salcha": (71.0, 9.032e-09, "usgs:15484000", None, ["salcha_general_stream_valley"], []),
          "matanuska": (65.0, 2.238e-08, "usgs:15284000", None, ["matanuska_general_stream_valley"], [])}


def yaml_width(case, width, wscale):
    s = open(W + "/cases.yaml").read(); a = re.search(rf"(?m)^{case}:", s).start(); m = re.search(r"\n[a-z]\w*:", s[a:]); b = a + 1 + m.start() if m else len(s); q = s[a:b]
    if re.search(r"(?m)^  stream: \{", q): q, n = re.subn(r"(?m)^(  stream: \{.*?width: )[\d.]+", rf"\g<1>{width}", q)
    else:
        line = f"  wscale: {wscale:.6g}".ljust(48) + f"# {width:g} m wide at the gauge, USGS measurements at mean flow (scratch/2026-12-24/usgs_widths)\n"
        q, n = re.subn(r"(?m)^  wscale: .*\n", line, q)
        if n == 0: q, n = re.subn(r"(?m)^  width_exp:", line + "  width_exp:", q)
    assert n == 1, (case, n); open(W + "/cases.yaml", "w").write(s[:a] + q + s[b:])


for basin in sys.argv[1:]:
    width, ref, gauge, seg, cases, tribs = BASINS[basin]
    for case in cases:
        D = f"{W}/runs/{case}"; p = D + "/mizuroute.param"; s = open(p).read(); w = float(re.search(r"(?m)^\s*wscale\s*=\s*(\S+)", s).group(1)); I = D + "/summa_inputs"
        if not os.path.exists(f"{H}/before/{case}"):
            os.makedirs(f"{H}/before/{case}")
            for f in (p, D + "/topology.nc", *(f"{I}/{x}" for x in ("attributes.nc", "coldState.nc", "coldState_cold.nc") if os.path.exists(f"{I}/{x}"))): shutil.copy2(f, f"{H}/before/{case}")
        with nc.Dataset(D + "/topology.nc") as t: A = float(np.sum(t["area"][:]))
        new = float(f"{width / np.sqrt(A):.6g}"); f = new / w
        with nc.Dataset(I + "/attributes.nc", "a") as a:
            r = np.where(np.ma.filled(a["streamSegId"][:], 0) > 0)[0]; ids = a["hruId"][:][r]; x = a["HRUarea"][:]; x[r] *= f; a["HRUarea"][:] = x; h = dict(zip(ids.tolist(), x[r].tolist()))
        for c in ("coldState.nc", "coldState_cold.nc"):
            if not os.path.exists(f"{I}/{c}"): continue
            with nc.Dataset(f"{I}/{c}", "a") as d:
                q = np.where(np.isin(d["hruId"][:], ids))[0]; x = d["DOMarea"][:]; y = np.ma.filled(x[0, q], 0); x[0, q] = np.where(y > 0, y * f, x[0, q]); d["DOMarea"][:] = x
                y = np.ma.filled(x[0, q], 0); assert all(abs(y[k][(y[k] > 0) & (y[k] < 1e12)].sum() / h[int(d["hruId"][i])] - 1) < 1e-4 for k, i in enumerate(q)), (case, c)
        open(p, "w").write(re.sub(r"(?m)^(\s*wscale\s*=\s*)\S+", lambda m: f"{m.group(1)}{new:.6g}", s))
        rows = set_reach_roughness(D + "/topology.nc", p, ref, gauge, seg)[2]; yaml_width(case, width, new)
        print(f"{case}: x{f:.3f}, wscale {w:.6g} -> {new:.6g}; stream HRU m2", {k: round(v) for k, v in h.items()}, "n", [(i, round(float(n), 3)) for i, n, _ in rows])
        if case in ("lemon_stream_grus", "lemon_general_stream") or basin == "wolverine":
            for t in tribs:
                if ("general" in t) == ("general" in case): yaml_width(t, width, new)
