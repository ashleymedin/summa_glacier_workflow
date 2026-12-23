#!/usr/bin/env python3
"""Trial forcing for lemon_stream_grus: precipitation scaled by calendar month and HRU to PRISM's normals (over the forcing's own WY2006-26 months), the glacier domains' frozenPrecipMultip lowered so their snowfall stays the stakes'; a reach takes its GRU's lowest HRU: build.py"""
import glob, os, shutil; from concurrent.futures import ProcessPoolExecutor
import geopandas as gpd, netCDF4 as n, numpy as np, rasterio, rasterio.mask
H = os.path.dirname(os.path.abspath(__file__)); R = "runs/lemon_stream_grus"; F = sorted(glob.glob(f"{R}/forcing/*.nc")); OUT = f"{H}/forcing"; REACH = {8: 1, 9: 3, 10: 5}
def total(f):
    with n.Dataset(f) as d: t = n.num2date(d["time"][0], d["time"].units); return (t.year, t.month), np.ma.filled(d["pptrate"][:].astype(float), 0).sum(0) * 3600
def write(a):
    f, k = a; o = f"{OUT}/{os.path.basename(f)}"; shutil.copy(f, o)
    with n.Dataset(o, "a") as d: d["pptrate"][:] = d["pptrate"][:] * k[None, :]
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); hf = gpd.read_file(glob.glob("data/domain_LemonCreek_grus/shapefiles/catchment/*_HRUs_elevation.shp")[0]).sort_values("HRU_ID")
    with rasterio.open("data/external/PRISM_AK/PRISM_ppt_ak_1981_2010.tif") as r: P = np.array([[float(rasterio.mask.mask(r, [g], crop=True, all_touched=True, filled=False, indexes=m)[0].mean()) for g in hf.to_crs(r.crs).geometry.translate(360)] for m in range(1, 13)])
    ids = [int(x) for x in n.Dataset(F[0])["hruId"][:]]; P = np.array([P[:, REACH.get(i, i) - 1] for i in ids]).T
    with ProcessPoolExecutor(4) as p:
        T = dict(p.map(total, F)); M = np.array([np.mean([v for (y, k), v in T.items() if k == m and (y, k) >= (2005, 10)], axis=0) for m in range(1, 13)]); K = P / M
        list(p.map(write, [(f, K[k[1] - 1]) for f, k in zip(F, T)]))
    print("HRU", ids); print("factor by month\n", K.round(2)); print("year", (P.sum(0) / M.sum(0)).round(2)); np.savetxt(f"{H}/factor.csv", K, delimiter=",", header=",".join(map(str, ids)), fmt="%.4f")
    I = f"{H}/inputs"; shutil.copytree(f"{R}/summa_inputs", I, dirs_exist_ok=True); y = n.Dataset([x for x in glob.glob(f"{R}/onestage_rerun/sample_819_height2/output/*_day.nc") if "spinup" not in x][0]); mo = np.array([t.month for t in n.num2date(y["time"][:], y["time"].units)]); S = np.ma.filled(y["scalarSnowfall_mean"][:].astype(float), 0); S = np.where((S > 0) & (S < 1), S, 0); S = np.array([S[mo == m].sum(0) for m in range(1, 13)]); order = [int(x) for x in y["hruId"][:]]
    with n.Dataset(f"{I}/trialParams.nc", "a") as d, n.Dataset(f"{I}/coldState.nc") as c:
        v = d["frozenPrecipMultip"]; x = np.ma.filled(v[:].astype(float), 1.0); typ = c["domType"][:]; th = [int(q) for q in d["hruId"][:]]; ch = [int(q) for q in c["hruId"][:]]
        for k in range(x.shape[0]):
            for j, h in enumerate(th):
                q = typ[ch.index(h), k] if typ.shape[0] == len(ch) else typ[k, ch.index(h)]; s = S[:, order.index(h), k] if S.shape[1] == len(order) else S[:, k, order.index(h)]
                if not np.ma.is_masked(q) and q in (2, 3, 4) and s.sum() > 0: f = (s * K[:, ids.index(h)]).sum() / s.sum(); print(f"HRU {h} domain {k + 1}: snowfall-weighted factor {f:.2f}, multiplier {x[k, j]:.3f} -> {x[k, j] / f:.3f}"); x[k, j] /= f
        v[:] = x
