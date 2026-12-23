"""Each spun-up start state against the one before: soil temperature and ice at the bottom and at 1-3 m of the upland, the stream HRUs' area and bed, glacier ice: states.py <case> ..."""
import os, sys, numpy as np, netCDF4 as nc
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + "/../../..")
F = lambda v: np.where(np.abs(x := np.ma.filled(v[:].astype(float), np.nan)) < 1e8, x, np.nan)
def soil(d, h, m):
    ns, nl, nt = (int(max(np.ma.filled(d[k][:], 0)[-1 if False else 0, h, m] if d[k].ndim == 3 else np.ma.filled(d[k][:], 0)[h, m], 0)) for k in ("nSnow", "nLake", "nSoil"))
    a = ns + nl; return F(d["mLayerTemp"])[a:a + nt, h, m] - 273.16, F(d["mLayerVolFracIce"])[a:a + nt, h, m], np.cumsum(F(d["mLayerDepth"])[a:a + nt, h, m])
for c in sys.argv[1:]:
    o, n = nc.Dataset(f"{H}/before/{c}/coldState.nc"), nc.Dataset(f"{W}/runs/{c}/summa_inputs/coldState.nc"); t = np.ma.filled(n["domType"][:], 0)
    bad = [v for v in n.variables if n[v].dtype.kind == "f" and np.isnan(np.ma.filled(n[v][:], 0)).any()]
    print(f"== {c} NaN {bad} update day {np.unique(np.ma.filled(n['updateJulDay'][:], -1))} area-change mass {np.nanmax(np.abs(F(n['glacMass4AreaChange'])))}")
    for h, i in enumerate(n["hruId"][:]):
        r = []
        for m in range(t.shape[1]):
            if t[h, m] not in (1, 6): continue
            if F(n["DOMarea"])[0, h, m] <= 0 or not F(n["DOMarea"])[0, h, m] > 0: continue
            s = [f"{q[-1]:.2f}C/{e[-1]:.2f}" + f" 1-3m {np.mean(q[(z > 1) & (z < 4)]):.2f}C/{np.mean(e[(z > 1) & (z < 4)]):.2f}" if len(q) else "none" for q, e, z in (soil(o, h, m), soil(n, h, m))]
            r.append(f"dom{int(t[h, m])} {F(n['DOMarea'])[0, h, m]/1e6:.3f}km2 old {s[0]} -> new {s[1]}")
        print("  HRU", int(i), "; ".join(r))
