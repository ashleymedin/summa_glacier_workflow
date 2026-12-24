#!/usr/bin/env python3
"""Gauge-scaled rain into Lemon's added-data forcing: check the new station_corrected against the old (rain alone may differ), swap them (the old kept as station_corrected_rawrain), and put its pptrate in lemon_stream_grus's forcing (lemon_stream_trib is rebuilt from it), each HRU taking the land HRU whose old pptrate it held: install.py check | swap"""
import glob, os, sys; from concurrent.futures import ProcessPoolExecutor; import netCDF4 as n, numpy as np
W = os.path.abspath(f"{os.path.dirname(os.path.abspath(__file__))}/../../.."); S = f"{W}/data/domain_LemonCreek_grus/forcing/SUMMA_input"; A, B = f"{S}/station_corrected", f"{S}/station_corrected_new"; C = [f"{W}/runs/{c}/forcing" for c in ("lemon_stream_grus",)]; T = f"{W}/scratch/2026-12-24/lemon_rain/forcing_gauge"
g = lambda d, v: np.ma.filled(d[v][:].astype(float), np.nan)
def check(b):
    with n.Dataset(f"{A}/{b}") as o, n.Dataset(f"{B}/{b}") as w:
        bad = [v for v in o.variables if v != "pptrate" and not np.array_equal(o[v][:], w[v][:])]; p, q = g(o, "pptrate"), g(w, "pptrate"); cold = g(o, "airtemp") < 271; cs = float(np.abs(q - p)[cold].max()) if cold.any() else 0.0; m = []
        for c in C:
            with n.Dataset(f"{c}/{b}") as d: x = g(d, "pptrate"); m.append([int(np.argmin([np.abs(x[:, k] - p[:, j]).max() for j in range(p.shape[1])])) for k in range(x.shape[1])]); e = max(np.abs(x[:, k] - p[:, j]).max() for k, j in enumerate(m[-1])); assert e < 1e-9, (c, b, e)
        with n.Dataset(f"{T}/{b}") as d: t = float(np.abs(g(d, "pptrate")[:, :p.shape[1]] - q).max()) * 3600
    return bad, cs, m, t, p.sum(0) * 3600, q.sum(0) * 3600
def put(a):
    c, b, m = a
    with n.Dataset(f"{B if os.path.isdir(B) else A}/{b}") as w, n.Dataset(f"{c}/{b}", "a") as d: d["pptrate"][:] = g(w, "pptrate")[:, m]
if __name__ == "__main__":
    F = sorted(os.path.basename(f) for f in glob.glob(f"{A}/*.nc")); assert F == sorted(os.path.basename(f) for f in glob.glob(f"{B}/*.nc"))
    with ProcessPoolExecutor(4) as x:
        R = list(x.map(check, F)); y = len(F) / 12; bad = {v for r in R for v in r[0]}; wetmaps = [{tuple(r[2][k]) for r in R} for k in range(len(C))]
        print("other variables changed:", bad or "none", "| max change of precipitation below 271 K, mm/h", max(r[1] for r in R) * 3600, "| max difference from the tested forcing, mm/h", round(max(r[3] for r in R), 6)); print("land HRU of each case HRU:", wetmaps); print("precipitation mm/yr old", (sum(r[4] for r in R) / y).round(0), "new", (sum(r[5] for r in R) / y).round(0))
        assert not bad and all(len(z) == 1 for z in wetmaps)
        if sys.argv[1] == "swap": list(x.map(put, [(c, b, list(next(iter(z)))) for c, z in zip(C, wetmaps) for b in F])); os.rename(A, f"{S}/station_corrected_rawrain"); os.rename(B, A); print("swapped")
