#!/usr/bin/env python3
"""Trial forcing for lemon_stream_grus: rain alone scaled by HRU, a reach taking its GRU's lowest HRU: build.py stakes | gauge
stakes: each HRU's stake snowfall factor (station_corrected/corrections.csv); gauge: the airport's catch over the forcing by month, raised to the 1280 m station's Jul-Sep 2026 ratio (SA shield, 0.00066 m-1, scratch/2026-11-26/lemon1280/rain_grad.py)"""
import glob, os, shutil, sys; from concurrent.futures import ProcessPoolExecutor
import netCDF4 as n, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(f"{H}/../../.."); sys.path.insert(0, W); from correct_forcing_to_station import snow_fraction  # noqa: E402
K = sys.argv[1]; OUT = f"{H}/forcing_{K}"; F = sorted(glob.glob(f"{W}/runs/lemon_stream_grus/forcing/*.nc")); REACH = {8: 1, 9: 3, 10: 5}; S = f"{W}/data/domain_LemonCreek_grus/forcing/SUMMA_input"
def row(f, k): return np.array([float(x) for x in next(l for l in open(f) if l.startswith(k + ",")).strip().split(",")[1:] if x and not x.endswith(" h")])
Z = np.array([822, 1291, 868, 1153, 442, 828, 1173.]); AIR = row(f"{S}/station_corrected_stakesrain/corrections.csv", "pptrate_gauge_6m_by_month")
M = np.tile(row(f"{S}/station_corrected/corrections.csv", "frozenPrecipMultip_glacier"), (12, 1)) if K == "stakes" else AIR[:, None] * (1 + 0.00066 * (Z - 6))
def one(f):
    o = f"{OUT}/{os.path.basename(f)}"; shutil.copy(f, o)
    with n.Dataset(o, "a") as d:
        ids = [REACH.get(int(i), int(i)) - 1 for i in d["hruId"][:]]; mo = np.array([t.month for t in n.num2date(d["time"][:], d["time"].units)]) - 1; g = lambda v: np.ma.filled(d[v][:].astype(float), np.nan); p = g("pptrate")
        r = 1 - snow_fraction(g("airtemp"), g("spechum"), g("airpres"), TC, TR); q = p * (1 + (M[mo][:, ids] - 1) * r); d["pptrate"][:] = q; return (p * r).sum(0) * 3600, (q * r).sum(0) * 3600, (p * (1 - r)).sum(0) * 3600, ids
TC, TR = 273.66, 2.0
for l in open(f"{W}/runs/lemon_stream_grus/summa_inputs/localParamInfo.txt"):
    if l.startswith("tempCritRain"): TC = float(l.split("|")[1].replace("d", "e"))
    if l.startswith("tempRangeTimestep"): TR = float(l.split("|")[1].replace("d", "e"))
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with ProcessPoolExecutor(3) as x: R = list(x.map(one, F))
    y = len(F) / 12; a, b, s = (sum(r[k] for r in R) / y for k in range(3)); print(K, "crit, range", TC, TR); print("HRU", [i + 1 for i in R[0][3]]); print("rain mm/yr", a.round(0)); print("scaled", b.round(0)); print("factor", (b / a).round(2)); print("snow, unchanged", s.round(0))
